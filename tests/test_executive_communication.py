"""Presentation, scope and privacy regressions using synthetic local evidence."""
import unittest
from unittest.mock import Mock
from types import SimpleNamespace as NS
from aurix.executive import ExecutivePlanner
from aurix.executive.controller import ExecutiveController
from aurix.executive.executor import ExecutiveExecutor
from aurix.executive.observations import Execution, Observation, Metric, Process
from aurix.executive.communication import concise
from aurix.executive.reasoning import interpret
from aurix.executive.policy import classify_request, is_detailed_request
from aurix.handlers.response_types import LocalSpeechResponse
from aurix.generative import GenerationResult

def fixture(cpu=5, ram=65, disk=41):
    r=Mock()
    r.snapshot.return_value=dict(cpu_percent=cpu,memory=NS(percent=ram,available=5*2**30),
                                 swap=NS(percent=2),disk=NS(percent=disk,free=280*2**30))
    r.top_processes.return_value=[dict(name=f"App{i}",pid=i,rss=(100+i)*2**20) for i in range(5)]
    r.last_provider="pdh_records"
    ex=ExecutiveExecutor(resource_factory=lambda:r)
    return r,ex

class CommunicationTests(unittest.TestCase):
    def test_concise_is_default_cli(self):
        r,ex=fixture()
        answer=ExecutiveController(executor=ex).handle("Why is my laptop slow?",typed=True)
        self.assertIsInstance(answer,LocalSpeechResponse)
        self.assertIn("no obvious high-load warning",answer)
        self.assertIn("whole system",answer)
        self.assertIn("CPU 5.0%",answer)
        self.assertNotIn("PID",answer)
        r.snapshot.assert_called_once()

    def test_detailed_cli(self):
        r,ex=fixture()
        result=ExecutiveController(executor=ex).handle("/diagnose performance detailed",typed=True)
        self.assertIn("PID",result)
        self.assertIn("System disk free",result)
        self.assertIn("One snapshot",result)
        r.snapshot.assert_called_once()
        r.top_processes.assert_called_once_with(5)

    def test_backwards_api(self):
        _,ex=fixture()
        self.assertIn("Top accessible processes",ExecutiveController(executor=ex).diagnose("/diagnose performance",typed=True).text)

    def test_details_no_scope_escalation(self):
        for request in ("/diagnose gpu","/diagnose cpu and ram","/diagnose performance"):
            with self.subTest(request=request):
                self.assertEqual(classify_request(request),classify_request(request+" detailed"))
                self.assertTrue(is_detailed_request(request+" detailed"))

    def test_invalid_details_rejected(self):
        r,ex=fixture()
        for request in ("/diagnose detailed", "/diagnose cpu detailed detailed",
                        "/diagnose performance detailed; shutdown computer",
                        "/diagnose cpu\ndetailed", "why is my laptop slow detailed",
                        "/diagnose cpu detailed open chrome"):
            with self.subTest(request=request):
                self.assertIsNone(classify_request(request))
                self.assertEqual(ExecutiveController(executor=ex).diagnose(request,typed=True).status,"rejected")
        r.snapshot.assert_not_called()

    def test_hinglish(self):
        _,ex=fixture(ram=91)
        answer=ExecutiveController(executor=ex).handle("Mera laptop aaj kaafi slow kyun chal raha hai?",typed=True)
        self.assertIn("memory pressure ek possible reason",answer)
        self.assertIn("91.0%",answer)
        self.assertIn("exact cause confirm nahi hota",answer)

    def test_hindi_detected(self):
        _,ex=fixture()
        answer=ExecutiveController(executor=ex).handle("मेरा लैपटॉप धीमा क्यों चल रहा है",typed=True)
        self.assertIn("abhi ke readings",answer)

    def test_high_disk_not_speed(self):
        _,ex=fixture(disk=96)
        answer=ExecutiveController(executor=ex).handle("/diagnose performance",typed=True)
        self.assertIn("96.0%",answer)
        self.assertIn("capacity alone does not indicate disk speed",answer)
        self.assertNotIn("memory pressure",answer.lower())

    def test_partial_resource_uncertainty(self):
        _,ex=fixture(cpu=None,ram=65,disk=None)
        answer=ExecutiveController(executor=ex).handle("/diagnose performance",typed=True)
        self.assertIn("incomplete",answer)
        self.assertNotIn("CPU 0",answer)
        self.assertNotIn("no obvious high-load warning",answer)

    def test_missing_everything(self):
        r,ex=fixture()
        r.snapshot.side_effect=RuntimeError()
        r.top_processes.side_effect=RuntimeError()
        answer=ExecutiveController(executor=ex).handle("/diagnose performance",typed=True)
        self.assertIn("couldn't retrieve",answer)
        self.assertNotIn("no obvious",answer)

    def test_partial_process_data(self):
        r,ex=fixture()
        r.top_processes.return_value=[{"name":"App", "pid":1, "rss":100},
                                     {"name":"Bad", "pid":1, "rss":100},
                                     {"name":"Bad", "pid":2, "rss":-10}]
        result=ExecutiveController(executor=ex).diagnose("/diagnose top processes",typed=True,detailed=False)
        self.assertEqual(result.status,"partial")
        self.assertEqual(len(result.execution.observations[0].processes),1)
        self.assertIn("partial data",result.text)

    def test_model_receives_request_not_evidence(self):
        r,ex=fixture(ram=91)
        provider=Mock()
        provider.generate_plan.return_value=GenerationResult("completed",'{"tools":["resource_status","top_processes"]}')
        controller=ExecutiveController(planner=ExecutivePlanner(provider),executor=ex)
        answer=controller.handle("/diagnose performance detailed",typed=True,use_model=True)
        provider.generate_plan.assert_called_once_with("/diagnose performance detailed")
        self.assertIn("91.0%",answer)
        self.assertIn("App4",answer)
        # The provider API takes the request; the actual transport's planning
        # prompt strips it down to fixed intent (covered by Phase 4 tests).
        from aurix.executive.planner import build_plan_messages
        self.assertNotIn("App4",str(build_plan_messages("/diagnose performance detailed")))

    def test_model_plan_failure_fails_closed(self):
        r,ex=fixture()
        planner=Mock()
        for bad in (None,{}):
            planner.plan.return_value=bad
            answer=ExecutiveController(planner=planner,executor=ex).handle("/diagnose cpu",typed=True)
            self.assertIn("plan is unavailable",answer)
        planner.plan.side_effect=RuntimeError("secret")
        self.assertNotIn("secret",ExecutiveController(planner=planner,executor=ex).handle("/diagnose cpu",typed=True))
        r.snapshot.assert_not_called()

    def test_model_partial_scope_no_disk_claim(self):
        _,ex=fixture()
        provider=Mock()
        provider.generate_plan.return_value=GenerationResult("completed",'{"tools":["cpu_status","memory_status"]}')
        result=ExecutiveController(planner=ExecutivePlanner(provider),executor=ex).diagnose(
            "/diagnose performance",typed=True,use_model=True,detailed=False)
        self.assertIn("incomplete",result.text)
        self.assertNotIn("system disk used",result.text)
        self.assertNotIn("PID",result.text)

    def test_low_percent_zero_valid(self):
        _,ex=fixture(cpu=0,ram=0,disk=0)
        answer=ExecutiveController(executor=ex).handle("/diagnose performance",typed=True)
        self.assertIn("CPU 0.0%",answer)
        self.assertIn("RAM 0.0%",answer)

    def test_rendering_no_extra_provider_reads(self):
        r,ex=fixture()
        plan=ExecutivePlanner().plan("/diagnose performance",typed=True)
        result=ex.execute("/diagnose performance",plan,typed=True)
        short=concise(result,performance=True)
        long=interpret(result,performance=True)
        self.assertLess(len(short),len(long))
        r.snapshot.assert_called_once()
        r.top_processes.assert_called_once_with(5)

    def test_speech_denied_even_details(self):
        r,ex=fixture()
        answer=ExecutiveController(executor=ex).handle("/diagnose cpu detailed",typed=True,spoken=True)
        self.assertIn("type",answer)
        r.snapshot.assert_not_called()
