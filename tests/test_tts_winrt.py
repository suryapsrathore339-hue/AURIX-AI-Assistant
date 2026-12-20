"""WinRT adapter tests: synthetic WAV, no native audio or process launch."""
import base64
import io
import json
import wave
import unittest
import subprocess
from types import SimpleNamespace
from unittest.mock import Mock,patch
from aurix.core.exceptions import SpeechSynthesisError
from aurix.handlers.memory import MemoryResponse
from aurix.handlers.response_types import LocalSpeechResponse
from aurix.tts.winrt import WinRTTTS, _parse_audio
from aurix.tts.manager import TTSManager

def wav_data():
    out=io.BytesIO()
    with wave.open(out,"wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(b"\x00\x00"*32)
    return out.getvalue()

WAV=wav_data()

def output(voice="Microsoft Heera",locale="en-IN",audio=WAV):
    return json.dumps({"voice":voice,"locale":locale,"audio":base64.b64encode(audio).decode("ascii")})

class TestWinRT(unittest.TestCase):
    def setUp(self):
        self.runner=Mock(return_value=SimpleNamespace(stdout=output()))
        self.player=Mock()
        self.fallback=Mock()
        self.backend=WinRTTTS(self.fallback,runner=self.runner,player=self.player)
        settings=SimpleNamespace(tts_max_text_length=2000,tts_offline_voice="",tts_prefer_female=True,
            tts_offline_rate=175,tts_offline_volume=1.0,tts_timeout=20)
        self.settings=settings
        for target,value in (("aurix.tts.winrt.config",settings),
                             ("aurix.tts.winrt._command",lambda:["fixed.exe","-File","helper.ps1"])):
            p=patch(target,value)
            p.start()
            self.addCleanup(p.stop)

    def payload(self):
        return json.loads(self.runner.call_args.kwargs["input"])

    def test_english_speech(self):
        result=self.backend.speak("Hello, Sir.")
        self.assertEqual(result.backend,"winrt")
        self.assertEqual(result.voice,"Microsoft Heera")
        self.assertEqual(result.language,"en-IN")
        self.assertEqual(result.audio_size,len(WAV))
        self.player.assert_called_once_with(WAV)
        self.fallback.speak.assert_not_called()

    def test_synthesis_only(self):
        result=self.backend.synthesize("Hello")
        self.assertEqual(result.wav,WAV)
        self.player.assert_not_called()

    def test_hindi_and_hinglish(self):
        self.runner.return_value.stdout=output("Microsoft Kalpana","hi-IN")
        self.backend.speak("नमस्ते","hi")
        self.assertEqual(self.payload()["text"],"नमस्ते")
        self.backend.speak("Aap kaise hain?","hinglish")
        self.assertEqual(self.payload()["text"],"आप कैसे हैं?")
        self.assertEqual(self.payload()["language"],"hi")
        self.assertEqual(self.player.call_count,2)

    def test_text_passed_as_data_only(self):
        value="'; Write-Output example; $(test); \"<xml>\""
        self.backend.synthesize(value)
        args,kwargs=self.runner.call_args
        self.assertEqual(args[0],["fixed.exe","-File","helper.ps1"])
        self.assertNotIn(value,str(args))
        self.assertEqual(self.payload()["text"],value)
        self.assertIs(kwargs["shell"],False)

    def test_voice_preference_and_rate(self):
        self.settings.tts_offline_voice="Heera"
        self.settings.tts_offline_rate=200
        self.settings.tts_offline_volume=0.5
        self.backend.synthesize("Hello","en-IN")
        self.assertEqual(self.payload()["preferred"],"Heera")
        self.assertEqual(self.payload()["language"],"en-IN")
        self.assertAlmostEqual(self.payload()["rate"],200/175)
        self.assertEqual(self.payload()["volume"],0.5)

    def test_timeout_before_playback_falls_back(self):
        self.runner.side_effect=subprocess.TimeoutExpired("helper",20)
        self.backend.speak("Aap kaise hain?","hinglish")
        self.fallback.speak.assert_called_once_with("Aap kaise hain?","hinglish")
        self.player.assert_not_called()

    def test_process_failure_falls_back(self):
        self.runner.side_effect=subprocess.CalledProcessError(1,"helper",stderr="private")
        self.backend.speak("Hello")
        self.fallback.speak.assert_called_once_with("Hello","en")

    def test_process_error_sanitized(self):
        self.runner.side_effect=RuntimeError("private details")
        with self.assertRaises(SpeechSynthesisError) as ctx:
            self.backend.synthesize("Hello")
        self.assertNotIn("private",str(ctx.exception))
        self.assertTrue(ctx.exception.__suppress_context__)

    def test_invalid_output_falls_back(self):
        for payload in ("not json","{}",output(audio=b"bad"),output(locale="hi-IN")):
            self.runner.return_value.stdout=payload
            self.backend.speak("Hello")
        self.assertEqual(self.fallback.speak.call_count,4)
        self.player.assert_not_called()

    def test_truncated_audio_falls_back(self):
        self.runner.return_value.stdout=output(audio=WAV[:-4])
        self.backend.speak("Hello")
        self.fallback.speak.assert_called_once()
        self.player.assert_not_called()

    def test_playback_failure_never_replays(self):
        self.player.side_effect=RuntimeError("speaker failure")
        with self.assertRaises(SpeechSynthesisError):
            self.backend.speak("Hello")
        self.fallback.speak.assert_not_called()

    def test_validation_before_process(self):
        for value in ("","   ",None,123,"a"*2001):
            with self.assertRaises(SpeechSynthesisError):
                self.backend.speak(value)
        self.runner.assert_not_called()
        self.fallback.speak.assert_not_called()

    def test_close_fallback(self):
        self.backend.close()
        self.fallback.close.assert_called_once()

    def test_private_marker_never_uses_backend(self):
        online=Mock()
        manager=TTSManager(online=online,offline=self.backend,enabled=True,online_enabled=True)
        self.assertIsNone(manager.speak(MemoryResponse("Private profile")))
        self.runner.assert_not_called()
        online.speak.assert_not_called()

    def test_local_marker_uses_winrt_not_online(self):
        online=Mock()
        manager=TTSManager(online=online,offline=self.backend,enabled=True,online_enabled=True)
        result=manager.speak(LocalSpeechResponse("Hello"),sensitive=False)
        self.assertEqual(result.backend,"winrt")
        online.speak.assert_not_called()

    def test_local_marker_fallback_stays_local(self):
        online=Mock()
        self.runner.side_effect=RuntimeError("failure")
        manager=TTSManager(online=online,offline=self.backend,enabled=True,online_enabled=True)
        manager.speak(LocalSpeechResponse("Hello"),sensitive=False)
        self.fallback.speak.assert_called_once_with("Hello","en")
        online.speak.assert_not_called()

    def test_no_fallback_after_playback_error_through_manager(self):
        online=Mock()
        self.player.side_effect=RuntimeError("failure")
        manager=TTSManager(online=online,offline=self.backend,enabled=True,online_enabled=True)
        self.assertIsNone(manager.speak(LocalSpeechResponse("Hello")))
        self.fallback.speak.assert_not_called()
        online.speak.assert_not_called()

    def test_explicit_incompatible_locale_rejected(self):
        with self.assertRaises(ValueError):
            _parse_audio(output(locale="en-IN"),"hi")

    def test_invalid_base64(self):
        with self.assertRaises(ValueError):
            _parse_audio(json.dumps({"voice":"Heera","locale":"en-IN","audio":"%%%%"}),"en")

if __name__=="__main__":
    unittest.main()
