"""Worker protocol tests with ordinary local Python child, no speech or network."""
import base64
import io
import json
import os
import sys
import time
import unittest
import wave
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from unittest.mock import Mock,patch

from aurix.core.exceptions import SpeechSynthesisError
from aurix.tts.winrt import WinRTTTS,_play
from aurix.tts.winrt_worker import PersistentSpeechWorker,WorkerError

CHILD = r"""
import json,os,sys,time
for line in sys.stdin:
    data=json.loads(line)
    if data.get("mode")=="hang":
        time.sleep(10)
    if data.get("mode")=="exit":
        sys.exit(1)
    if data.get("mode")=="oversize":
        print("x"*10000,flush=True)
        continue
    if data.get("mode")=="partial":
        print("partial",end="",flush=True)
        sys.exit(0)
    print(json.dumps({"pid":os.getpid(),"value":data.get("value")}),flush=True)
"""

class TestWorkerProtocol(unittest.TestCase):
    def setUp(self):
        self.worker=PersistentSpeechWorker([sys.executable,"-u","-c",CHILD], max_response=1024)
        self.addCleanup(self.worker.close)

    def request(self, data, timeout=5):
        return json.loads(self.worker.request(json.dumps(data),timeout))

    def test_reused_process_and_literal_text(self):
        first=self.request({"value":"one; $(example)"})
        second=self.request({"value":"two"})
        self.assertEqual(first["pid"],second["pid"])
        self.assertEqual(first["value"],"one; $(example)")
        self.assertEqual(second["value"],"two")

    def test_timeout_kills_worker_and_recovers(self):
        self.request({"value":"ready"})
        child=self.worker._process
        with self.assertRaises(WorkerError):
            self.request({"mode":"hang"},timeout=0.2)
        self.assertIsNotNone(child.poll())
        self.assertIsNone(self.worker._process)
        self.assertEqual(self.request({"value":"recovered"})["value"],"recovered")

    def test_crash_recovers(self):
        self.request({"value":"ready"})
        with self.assertRaises(WorkerError):
            self.request({"mode":"exit"})
        self.assertIsNone(self.worker._process)
        self.assertEqual(self.request({"value":"next"})["value"],"next")

    def test_oversize_and_partial_response(self):
        for mode in ("oversize","partial"):
            with self.assertRaises(WorkerError):
                self.request({"mode":mode})
            self.assertIsNone(self.worker._process)

    def test_concurrent_calls_serialized(self):
        with ThreadPoolExecutor(max_workers=4) as pool:
            results=list(pool.map(lambda i:self.request({"value":i}),range(16)))
        self.assertEqual([r["value"] for r in results],list(range(16)))
        self.assertEqual(len({r["pid"] for r in results}),1)

    def test_close_reaps_child_and_is_idempotent(self):
        self.request({"value":"hello"})
        child=self.worker._process
        self.worker.close()
        self.worker.close()
        self.assertIsNotNone(child.poll())
        self.assertIsNone(self.worker._thread)
        self.assertIsNone(self.worker._process)

    def test_rejects_invalid_framing_before_launch(self):
        for payload in ("","one\ntwo","one\rtwo","x"*100001,None):
            with self.assertRaises(WorkerError):
                self.worker.request(payload,1)
        self.assertIsNone(self.worker._process)

class TestBackendWorker(unittest.TestCase):
    def setUp(self):
        self.worker=Mock()
        self.factory=Mock(return_value=self.worker)
        self.fallback=Mock()
        self.player=Mock()
        self.backend=WinRTTTS(self.fallback,persistent=True,worker_factory=self.factory,player=self.player)
        self.addCleanup(self.backend.close)
        settings=SimpleNamespace(tts_max_text_length=2000,tts_offline_voice="",tts_prefer_female=True,
            tts_offline_rate=175,tts_offline_volume=1.0,tts_timeout=20)
        for target,value in (("aurix.tts.winrt.config",settings),
                             ("aurix.tts.winrt._worker_command",lambda:["fixed.exe","-File","worker.ps1"])):
            p=patch(target,value)
            p.start()
            self.addCleanup(p.stop)
        out=io.BytesIO()
        with wave.open(out,"wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(16000)
            w.writeframes(b"\x00\x00"*32)
        self.wav=out.getvalue()

    def reply(self,locale,voice):
        return json.dumps({"locale":locale,"voice":voice,"audio":base64.b64encode(self.wav).decode()})

    def test_backend_switches_language_and_reuses_worker(self):
        self.worker.request.side_effect=[self.reply("en-IN","Heera"),self.reply("hi-IN","Kalpana")]
        self.assertEqual(self.backend.speak("Hello","en").voice,"Heera")
        self.assertEqual(self.backend.speak("Aap kaise hain?","hinglish").voice,"Kalpana")
        self.factory.assert_called_once()
        payload=json.loads(self.worker.request.call_args.args[0])
        self.assertEqual(payload["text"],"आप कैसे हैं?")
        self.assertEqual(self.player.call_count,2)

    def test_failed_request_closes_worker_and_falls_back(self):
        self.worker.request.side_effect=WorkerError("timeout")
        self.backend.speak("Hello","en")
        self.worker.close.assert_called_once()
        self.fallback.speak.assert_called_once_with("Hello","en")
        self.player.assert_not_called()
        self.assertIsNone(self.backend._worker)

    def test_malformed_response_resets_worker(self):
        self.worker.request.return_value="invalid"
        self.backend.speak("Hello")
        self.worker.close.assert_called_once()

    def test_playback_failure_no_replay(self):
        self.worker.request.return_value=self.reply("en-IN","Heera")
        self.player.side_effect=RuntimeError("output error")
        with self.assertRaises(SpeechSynthesisError):
            self.backend.speak("Hello")
        self.fallback.speak.assert_not_called()

    def test_close_resources(self):
        self.worker.request.return_value=self.reply("en-IN","Heera")
        self.backend.synthesize("Hello")
        self.backend.close()
        self.worker.close.assert_called_once()
        self.fallback.close.assert_called_once()

class TestPython312Playback(unittest.TestCase):
    def test_no_snd_sync_required(self):
        fake=SimpleNamespace(SND_MEMORY=4,SND_NODEFAULT=2,PlaySound=Mock())
        with patch.dict(sys.modules,{"winsound":fake}):
            _play(b"synthetic")
        fake.PlaySound.assert_called_once_with(b"synthetic",6)

if __name__=="__main__":
    unittest.main()
