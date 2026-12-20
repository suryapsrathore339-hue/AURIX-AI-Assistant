"""Deterministic tests using fake voices and engines: no speaker/network access."""
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from aurix.handlers.memory import MemoryResponse
from aurix.handlers.response_types import LocalSpeechResponse
from aurix.tts.language import detect_language, normalize_hinglish
from aurix.tts.manager import TTSManager
from aurix.tts.offline import OfflineTTS
from aurix.core.exceptions import SpeechSynthesisError


class Voice:
    def __init__(self, name, code, gender="Female"):
        self.name, self.code, self.gender = name, code, gender
        self.Id = name

    def GetAttribute(self, key):
        return {"Language": self.code, "Gender": self.gender}[key]

    def GetDescription(self):
        return self.name


class TestLanguage(unittest.TestCase):
    def test_english(self):
        for text in ("Hello Sir", "CPU utilization is 25%.", "main.py", "Namaste, Sir.", "main", "RAM hai hai hai"):
            with self.subTest(text=text):
                self.assertEqual(detect_language(text), "en")

    def test_hindi(self):
        self.assertEqual(detect_language("नमस्ते सर"), "hi")

    def test_hinglish(self):
        for text in ("Aap kaise hain, Sir?", "Sir, aapki battery low hai. Charger connect kar lijiye.",
                     "Bataiye, aaj kis kaam se shuru karein?", "Aapka swagat hai; jab zarurat ho, bataiyega.",
                     "Main madad ke liye ready hoon. Aaj kya plan hai?"):
            self.assertEqual(detect_language(text), "hinglish")

    def test_short_technical_hinglish(self):
        for text in ("Sir, aapki battery low hai.", "Aapka CPU usage 25% hai.",
                     "Aapke documents ready hain."):
            self.assertEqual(detect_language(text), "hinglish")

    def test_grammar_does_not_trigger_on_isolated_or_protected_words(self):
        for text in ("aapki", "hai hai hai", "CPU hai", "aapka.py hai",
                     "https://example.org/aapki hai", "aapka CPU `hai`"):
            self.assertEqual(detect_language(text), "en")

    def test_normalize_preserves_english_and_numbers(self):
        self.assertEqual(normalize_hinglish("Aapki CPU usage 25% hai."), "आपकी CPU usage 25% है.")

    def test_protected_tokens(self):
        text = r'Aapka aaj main.py C:\main\aaj.txt https://example.org/aaj user@aaj.com aaj_value `main aaj` ```main aaj``` CPU RTX3050'
        self.assertEqual(normalize_hinglish(text), text.replace("Aapka aaj", "आपका आज", 1))

    def test_nonmatching_preserved(self):
        self.assertEqual(normalize_hinglish("AURIX Python C++ RTX 3050 🙂"), "AURIX Python C++ RTX 3050 🙂")

    def test_bounded_input(self):
        long = "Aapka aaj " * 1500
        self.assertEqual(detect_language(long), "en")
        self.assertEqual(normalize_hinglish(long), long)


class TestManager(unittest.TestCase):
    def setUp(self):
        self.online, self.offline = Mock(), Mock()
        self.manager = TTSManager(online=self.online, offline=self.offline,
                                  enabled=True, online_enabled=True, fallback_enabled=True)

    def test_local_hinglish_original_to_backend(self):
        self.manager.speak(LocalSpeechResponse("Aap kaise hain?"))
        self.offline.speak.assert_called_once_with("Aap kaise hain?", "hinglish")
        self.online.speak.assert_not_called()

    def test_private_never_speaks(self):
        self.manager.speak(MemoryResponse("Aap kaise hain?"))
        self.offline.speak.assert_not_called()
        self.online.speak.assert_not_called()

    def test_explicit_english(self):
        self.manager.speak("Aap kaise hain?", language="en")
        self.online.speak.assert_called_once_with("Aap kaise hain?", "en")

    def test_public_online(self):
        self.manager.speak("Aap kaise hain?")
        self.online.speak.assert_called_once_with("आप कैसे हैं?", "hi")

    def test_explicit_hinglish(self):
        self.manager.speak("Namaste", language="hinglish", sensitive=True)
        self.offline.speak.assert_called_once_with("Namaste", "hinglish")

    def test_online_failure_preserves_original_for_fallback(self):
        self.online.speak.side_effect = SpeechSynthesisError("test")
        self.manager.speak("Aap kaise hain?")
        self.offline.speak.assert_called_once_with("Aap kaise hain?", "hinglish")

    def test_sensitive_failure_never_uses_online(self):
        self.offline.speak.side_effect = SpeechSynthesisError("test")
        self.assertIsNone(self.manager.speak("Aap kaise hain?", sensitive=True))
        self.online.speak.assert_not_called()


class TestVoiceSelection(unittest.TestCase):
    def setUp(self):
        self.zira = Voice("Zira", "409")
        self.heera = Voice("Heera", "4009")
        self.kalpana = Voice("Kalpana", "439")
        self.david = Voice("David", "409", "Male")
        self.engine = Mock()
        self.voices = [self.david, self.zira, self.heera, self.kalpana]
        self.engine.GetVoices.return_value = SimpleNamespace(
            Count=len(self.voices), Item=lambda i:self.voices[i])
        self.backend = OfflineTTS(engine_factory=lambda:self.engine)
        settings = SimpleNamespace(tts_offline_rate=175, tts_offline_volume=1.0,
                                   tts_offline_voice="", tts_prefer_female=True,
                                   tts_max_text_length=2000)
        self.config = settings
        patcher = patch("aurix.tts.offline.config", settings)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_indian_english_priority(self):
        self.assertIs(self.backend.select_voice("en"), self.heera)

    def test_hindi_priority(self):
        self.assertIs(self.backend.select_voice("hi"), self.kalpana)

    def test_multi_language_token(self):
        voice=Voice("Mixed","bad!;409;4009;439")
        self.assertTrue(self.backend.matches_language(voice,"hi"))
        self.assertTrue(self.backend.matches_language(voice,"en"))

    def test_explicit_override(self):
        self.config.tts_offline_voice="zira"
        self.assertIs(self.backend.select_voice("en"),self.zira)

    def test_hinglish_normalized_only_with_compatible_voice(self):
        result=self.backend.speak("Aap kaise hain?", "hinglish")
        self.engine.Speak.assert_called_once_with("आप कैसे हैं?",16)
        self.assertEqual(result.voice,"Kalpana")

    def test_hinglish_fallback_roman(self):
        self.voices[:]=[self.david,self.zira]
        self.engine.GetVoices.return_value.Count=2
        result=self.backend.speak("Aap kaise hain?", "hinglish")
        self.engine.Speak.assert_called_once_with("Aap kaise hain?",16)
        self.assertEqual(result.voice,"Zira")
        self.assertEqual(result.language,"en")

    def test_override_does_not_send_devanagari_to_english(self):
        self.config.tts_offline_voice="zira"
        self.backend.speak("Aap kaise hain?", "hinglish")
        self.engine.Speak.assert_called_once_with("Aap kaise hain?",16)

    def test_english_and_native_hindi_unchanged(self):
        self.backend.speak("Hello Sir", "en")
        self.backend.speak("नमस्ते", "hi")
        self.assertEqual([c.args for c in self.engine.Speak.call_args_list],
                         [("Hello Sir",16),("नमस्ते",16)])

    def test_no_voices(self):
        self.engine.GetVoices.return_value.Count=0
        with self.assertRaises(SpeechSynthesisError):
            self.backend.speak("Hello", "en")


if __name__ == "__main__":
    unittest.main()
