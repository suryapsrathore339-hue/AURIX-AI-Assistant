import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from aurix.tts.language import detect_language, normalize_hinglish, prepare_local_speech
from aurix.tts.winrt import WinRTTTS

class PronunciationTests(unittest.TestCase):
    def test_samajhna_variants(self):
        for value in ("samajhna", "samjhna", "Samajhna", "Samjhna"):
            with self.subTest(value=value):
                self.assertEqual(normalize_hinglish(value), "समझना")
                self.assertEqual(prepare_local_speech(value, "hinglish"), "समझना")

    def test_natural_mixed_script(self):
        text = "Mujhe samajh nahi aa raha ye algorithm."
        self.assertEqual(detect_language(text), "hinglish")
        self.assertEqual(prepare_local_speech(text, "hinglish"), "मुझे समझ नहीं आ रहा ये एल्गोरिदम.")
        self.assertEqual(prepare_local_speech("मुझे algorithm समझ नहीं आ रहा।", "hi"),
                         "मुझे एल्गोरिदम समझ नहीं आ रहा।")

    def test_technical_speech_only(self):
        text = "Sir, aapka CPU usage 25% hai."
        self.assertEqual(normalize_hinglish(text), "Sir, आपका CPU usage 25% है.")
        self.assertEqual(prepare_local_speech(text, "hinglish"), "सर, आपका सी पी यू यूसेज 25% है.")
        self.assertEqual(prepare_local_speech(text, "en"), text)

    def test_common_sentence(self):
        self.assertEqual(prepare_local_speech("Yaar, aaj mera target complete nahi hua.", "hinglish"),
                         "यार, आज मेरा टारगेट कम्प्लीट नहीं हुआ.")
        self.assertEqual(prepare_local_speech("Main samajh raha hoon.", "hinglish"),
                         "मैं समझ रहा हूँ.")

    def test_code_and_unknowns(self):
        text = r"main.py C:\target\code.txt https://example.org/algorithm user@target.com target_value `samjhna CPU` ```target samjhna``` RTX3050 customUnknown"
        self.assertEqual(prepare_local_speech(text, "hinglish"), text)

    def test_english_homographs(self):
        self.assertEqual(detect_language("The main bar and mat have a blue hue."), "en")
        self.assertEqual(prepare_local_speech("main function", "hinglish"), "main function")
        self.assertEqual(prepare_local_speech("bar mat hue", "hinglish"), "bar mat hue")
        self.assertEqual(prepare_local_speech("Main bar and mat", "en"), "Main bar and mat")

    def test_repeat_normalization_stable(self):
        for text in ("Mujhe samajh nahi aa raha ye algorithm.", "Sir, aapka CPU usage 25% hai.",
                     "नमस्ते सर।"):
            with self.subTest(text=text):
                first = prepare_local_speech(text, "hinglish")
                self.assertEqual(prepare_local_speech(first, "hinglish"), first)

    def test_bounded(self):
        long = "samjhna " * 2000
        self.assertEqual(prepare_local_speech(long, "hinglish"), long)

    def test_winrt_local_payload_and_english_unchanged(self):
        runner = Mock(return_value=SimpleNamespace(stdout="synthetic"))
        engine = WinRTTTS(fallback=Mock(), runner=runner, player=Mock())
        settings = SimpleNamespace(tts_max_text_length=2000,tts_offline_voice="",tts_prefer_female=True,
                                   tts_offline_rate=175,tts_offline_volume=1.0,tts_timeout=20)
        with patch("aurix.tts.winrt.config",settings), patch("aurix.tts.winrt._command",return_value=["fixed.exe"]), patch("aurix.tts.winrt._parse_audio",return_value=object()):
            for text, lang, expected in (
                ("Mujhe samjhna hai algorithm.", "hinglish", "मुझे समझना है एल्गोरिदम."),
                ("मुझे algorithm समझना है।", "hi", "मुझे एल्गोरिदम समझना है।"),
                ("The algorithm uses CPU.", "en", "The algorithm uses CPU."),
            ):
                engine.synthesize(text,lang)
                payload=json.loads(runner.call_args.kwargs["input"])
                self.assertEqual(payload["text"],expected)
                self.assertFalse(runner.call_args.kwargs["shell"])
        engine.close()

if __name__ == "__main__":
    unittest.main()
