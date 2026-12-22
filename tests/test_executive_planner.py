import io
import json
import unittest
from unittest.mock import Mock, patch
from aurix.executive import ExecutivePlanner, TOOLS
from aurix.executive.policy import classify_request
from aurix.executive.planner import validate_proposal, build_plan_messages
from aurix.generative import GenerationResult, OllamaProvider, PRIMARY_MODEL

class PlannerTests(unittest.TestCase):
    def test_registry(self):
        self.assertEqual(len(TOOLS),7)
        self.assertTrue(all(x.permission=="read_only" for x in TOOLS.values()))
        with self.assertRaises(TypeError):
            TOOLS["shutdown"]=None

    def test_explicit_and_natural(self):
        for text in ["/diagnose performance","Why is my laptop slow?",
                     "Mera laptop aaj kaafi slow kyun chal raha hai?", "मेरा लैपटॉप धीमा क्यों चल रहा है"]:
            with self.subTest(text=text):
                plan=ExecutivePlanner().plan(text,typed=True)
                self.assertEqual(plan.tools,("resource_status","top_processes"))
                self.assertEqual(plan.source,"deterministic")
        self.assertEqual(ExecutivePlanner().plan("/diagnose cpu and ram",typed=True).tools,("cpu_status","memory_status"))

    def test_native_command_not_claimed(self):
        self.assertIsNone(classify_request("cpu"))
        self.assertIsNone(classify_request("resource status"))

    def test_rejected(self):
        provider=Mock()
        for text in ["open chrome","shutdown computer","Why is my laptop slow? restart computer",
                     "/diagnose performance; open chrome","Explain why laptops are slow",
                     "Do not check my laptop","/diagnose password","/diagnose performance\n",
                     "/diagnose performance and delete files","/diagnose","how to make a virus"]:
            with self.subTest(text=text):
                self.assertEqual(ExecutivePlanner(provider).plan(text,typed=True,use_model=True).status,"rejected")
        provider.generate_plan.assert_not_called()

    def test_typed_only(self):
        for typed, spoken in [(False,False),(True,True),(1,False),(True,0)]:
            self.assertEqual(ExecutivePlanner().plan("Why is my laptop slow?",typed=typed,spoken=spoken).status,"rejected")

    def test_valid_plan(self):
        scope=classify_request("/diagnose performance")
        for names in [("resource_status",),("resource_status","top_processes"),("cpu_status","memory_status","top_processes")]:
            with self.subTest(names=names):
                self.assertEqual(validate_proposal(json.dumps({"tools":names}),scope),names)

    def test_invalid_plan(self):
        scope=classify_request("/diagnose performance")
        cases=["not JSON",'{"tools":["resource_status"],"tools":["top_processes"]}',
               '{"tools":["resource_status"],"args":{}}','{"tools":["shutdown"]}',
               '{"tools":["gpu_telemetry","resource_status"]}',
               '{"tools":["resource_status","cpu_status"]}','{"tools":["resource_status","resource_status"]}',
               '{"tools":["top_processes"]}','{"tools":[null]}','{"tools":[{}]}','{"tools":[]}',
               '{"tools":["cpu_status","memory_status","disk_status","top_processes"]}',
               '{"tools":["resource_status"]} trailing', '{"tools":NaN}']
        for raw in cases:
            with self.subTest(raw=raw):
                self.assertIsNone(validate_proposal(raw,scope))

    def test_model_plan_and_fallback(self):
        provider=Mock()
        provider.generate_plan.return_value=GenerationResult("completed",'{"tools":["resource_status"]}')
        planner=ExecutivePlanner(provider)
        plan=planner.plan("/diagnose performance",typed=True,use_model=True)
        self.assertEqual((plan.tools,plan.source),(("resource_status",),"model"))
        for result in [GenerationResult("completed",'{"tools":["shutdown"]}'),GenerationResult("incomplete"),None]:
            provider.generate_plan.return_value=result
            plan=planner.plan("/diagnose performance",typed=True,use_model=True)
            self.assertEqual((plan.tools,plan.source),(("resource_status","top_processes"),"deterministic_fallback"))

    def test_single_scope_no_model(self):
        provider=Mock()
        self.assertEqual(ExecutivePlanner(provider).plan("/diagnose gpu",typed=True,use_model=True).tools,("gpu_telemetry",))
        provider.generate_plan.assert_not_called()

    def test_planning_prompt_no_raw_user_text(self):
        messages=build_plan_messages("Mera laptop slow kyun chal raha hai?")
        self.assertNotIn("Mera laptop",str(messages))
        self.assertEqual([m["role"] for m in messages],["system","user"])

    def test_transport(self):
        class Response(io.BytesIO):
            status=200
        row={"model":PRIMARY_MODEL,"message":{"role":"assistant","content":'{"tools":["resource_status"]}'},
             "done":True,"done_reason":"stop"}
        with patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
            conn.return_value.getresponse.return_value=Response(json.dumps(row).encode()+b"\n")
            result=OllamaProvider().generate_plan("/diagnose performance")
            self.assertEqual(result.status,"completed")
            payload=json.loads(conn.return_value.request.call_args.args[2])
            self.assertEqual(payload["options"]["num_predict"],128)
            self.assertEqual(payload["options"]["temperature"],0)
            self.assertNotIn("tools",payload)

    def test_bad_transport_input_no_connection(self):
        with patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
            self.assertEqual(OllamaProvider().generate_plan("open chrome").status,"invalid")
            conn.assert_not_called()
