import unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock
from aurix.executive import ExecutivePlanner, ToolPlan
from aurix.executive.executor import ExecutiveExecutor
from aurix.executive.controller import ExecutiveController, claims_request
from aurix.executive.reasoning import interpret
from aurix.handlers.response_types import LocalSpeechResponse

def fixture(cpu=5, ram=91, disk=41):
    resource = Mock()
    resource.snapshot.return_value = dict(cpu_percent=cpu, memory=NS(percent=ram, available=2**30),
        swap=NS(percent=3), disk=NS(percent=disk, free=280*2**30))
    resource.top_processes.return_value = [dict(name="chrome.exe", pid=42, rss=512*2**20)]
    resource.last_provider = "pdh_records"
    battery = Mock()
    battery.snapshot.return_value = dict(percent=78, plugged=True)
    hardware = Mock()
    hardware.get.return_value = NS(status="completed", records=(
        {"Name":"RTX 3050", "temperature_c":37, "utilization_percent":0},))
    executor = ExecutiveExecutor(resource_factory=lambda: resource, battery_factory=lambda: battery,
                                  hardware_factory=lambda: hardware)
    return executor, resource, battery, hardware

class ExecutionTests(unittest.TestCase):
    def test_performance(self):
        executor, r, b, h = fixture()
        result = ExecutiveController(executor=executor).diagnose("Why is my laptop slow?", typed=True)
        self.assertEqual(result.status, "completed")
        self.assertIn("RAM: 91.0%", result.text)
        self.assertIn("may contribute", result.text)
        self.assertIn("cannot establish", result.text)
        self.assertIn("chrome.exe", result.text)
        r.snapshot.assert_called_once_with()
        r.top_processes.assert_called_once_with(5)
        b.snapshot.assert_not_called()
        h.get.assert_not_called()

    def test_snapshot_reused(self):
        executor, r, _, _ = fixture()
        result = ExecutiveController(executor=executor).diagnose("/diagnose cpu and ram", typed=True)
        self.assertEqual(result.status,"completed")
        r.snapshot.assert_called_once_with()
        self.assertIn("CPU: 5.0%",result.text)
        self.assertNotIn("System disk",result.text)
        r.top_processes.assert_not_called()

    def test_reject_forged_plans(self):
        executor,r,b,h=fixture()
        for names in (("shutdown",),("battery_status",),("top_processes",),
                      ("resource_status","cpu_status"),("resource_status","resource_status"),
                      ("resource_status",1), ("resource_status",)*4):
            with self.subTest(names=names):
                result=executor.execute("/diagnose performance",ToolPlan("planned","performance",names,"model"),typed=True)
                self.assertEqual(result.status,"rejected")
        r.snapshot.assert_not_called()
        r.top_processes.assert_not_called()
        b.snapshot.assert_not_called()
        h.get.assert_not_called()

    def test_recheck_scope(self):
        ex,r,_,_=fixture()
        plan=ExecutivePlanner().plan("/diagnose performance",typed=True)
        for text,typed,spoken in [("/diagnose gpu",True,False),("/diagnose performance; shutdown",True,False),
                                 ("/diagnose performance",False,False),("/diagnose performance",True,True),
                                 ("/diagnose performance",1,False)]:
            with self.subTest(text=text,typed=typed,spoken=spoken):
                self.assertEqual(ex.execute(text,plan,typed=typed,spoken=spoken).status,"rejected")
        r.snapshot.assert_not_called()

    def test_battery_and_gpu(self):
        ex,r,b,h=fixture()
        c=ExecutiveController(executor=ex)
        self.assertIn("Battery: 78.0%",c.diagnose("/diagnose battery",typed=True).text)
        self.assertIn("External power: connected",c.diagnose("/diagnose battery",typed=True).text)
        self.assertIn("37.0 C",c.diagnose("/diagnose gpu",typed=True).text)
        h.get.assert_called_once_with("gpu_telemetry")
        r.snapshot.assert_not_called()

    def test_missing_snapshot_partial(self):
        ex,r,_,_=fixture()
        r.snapshot.side_effect=OSError("secret path")
        result=ExecutiveController(executor=ex).diagnose("/diagnose performance",typed=True)
        self.assertEqual(result.status,"partial")
        self.assertIn("resource_status: unavailable",result.text)
        self.assertIn("Insufficient",result.text)
        self.assertNotIn("secret path",result.text)
        self.assertNotIn("RAM: 0",result.text)

    def test_invalid_numeric_evidence(self):
        ex,r,_,_=fixture(cpu=float("nan"),ram=True,disk=999)
        result=ExecutiveController(executor=ex).diagnose("/diagnose performance",typed=True)
        self.assertEqual(result.status,"partial")
        for value in ("CPU:", "RAM:", "System disk capacity used:"):
            self.assertNotIn(value,result.text)

    def test_process_name_sanitization_and_limit(self):
        ex,r,_,_=fixture()
        r.top_processes.return_value=[dict(name="[red]\x1b/path",pid=i,rss=100) for i in range(10)]
        result=ExecutiveController(executor=ex).diagnose("/diagnose top processes",typed=True)
        self.assertEqual(len(result.execution.observations[0].processes),5)
        self.assertNotIn("[red]",result.text)
        self.assertNotIn("\x1b",result.text)

    def test_unavailable_gpu(self):
        ex,_,_,h=fixture()
        h.get.return_value=NS(status="unavailable",records=())
        result=ExecutiveController(executor=ex).diagnose("/diagnose gpu",typed=True)
        self.assertEqual(result.status,"unavailable")
        self.assertIn("unavailable",result.text)
        self.assertNotIn("0.0%",result.text)

    def test_disk_capacity_not_speed(self):
        ex,_,_,_=fixture(cpu=92,ram=50,disk=97)
        result=ExecutiveController(executor=ex).diagnose("/diagnose performance",typed=True)
        self.assertIn("CPU load is high",result.text)
        self.assertIn("capacity alone does not measure disk speed",result.text)
        self.assertNotIn("High RAM use",result.text)

    def test_hinglish_and_local_speech(self):
        ex,_,_,_=fixture()
        answer=ExecutiveController(executor=ex).handle("Mera laptop aaj kaafi slow kyun chal raha hai?",typed=True)
        self.assertIsInstance(answer,LocalSpeechResponse)
        self.assertIn("memory pressure ek possible reason",answer)

    def test_unknown_or_spoken(self):
        ex,r,_,_=fixture()
        c=ExecutiveController(executor=ex)
        self.assertTrue(claims_request("/diagnose performance; open chrome"))
        self.assertFalse(claims_request("cpu"))
        for text,spoken in [("/diagnose performance; open chrome",False),("/diagnose performance",True)]:
            self.assertEqual(c.diagnose(text,typed=True,spoken=spoken).status,"rejected")
        r.snapshot.assert_not_called()

    def test_model_plan_scope_rechecked(self):
        ex,r,_,_=fixture()
        planner=Mock()
        planner.plan.return_value=ToolPlan("planned","performance",("shutdown",),"model")
        result=ExecutiveController(planner=planner,executor=ex).diagnose("/diagnose performance",typed=True,use_model=True)
        self.assertEqual(result.status,"rejected")
        r.snapshot.assert_not_called()

    def test_all_unavailable(self):
        ex,r,_,_=fixture()
        r.snapshot.side_effect=RuntimeError()
        r.top_processes.side_effect=RuntimeError()
        result=ExecutiveController(executor=ex).diagnose("/diagnose performance",typed=True)
        self.assertEqual(result.status,"unavailable")
        self.assertNotIn("No high-load threshold",result.text)

if __name__=="__main__":
    unittest.main()
