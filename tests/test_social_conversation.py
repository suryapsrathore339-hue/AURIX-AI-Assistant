import unittest
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from unittest.mock import Mock
from types import SimpleNamespace

from aurix.handlers.memory import MemoryResponse
from aurix.handlers.personalization import PersonalizationHandler, is_social_command
from aurix.handlers.response_types import LocalSpeechResponse
from aurix.personalization import UserProfile, ProfileResult
from aurix.personalization.conversation import ALIASES, parse_social, SocialResponseSelector
from aurix.tts.manager import TTSManager


class TestSocialParsing(unittest.TestCase):
    def test_greeting(self):
        for phrase in ("hey AURIX","Hello!","Hi Aurix","नमस्कार","namaste aurix"):
            self.assertEqual(parse_social(phrase).kind,"greeting")

    def test_language_hints(self):
        for text,language in (("how's it going?","english"),("kya haal hai?","hinglish"),
                              ("क्या हाल है।","hindi"),("How’s it going?","english")):
            self.assertEqual(parse_social(text).language,language)

    def test_gratitude(self):
        for phrase in ("thanks aurix","shukriya aurix","बहुत धन्यवाद"):
            self.assertEqual(parse_social(phrase).kind,"thanks")

    def test_readiness(self):
        for phrase in ("Let's get back to work","are you ready?","kaam shuru karein","काम शुरू करें"):
            self.assertEqual(parse_social(phrase).kind,"readiness")

    def test_correction(self):
        for phrase in ("what do you think about my approach?","challenge my assumptions","meri reasoning check karo"):
            self.assertEqual(parse_social(phrase).kind,"correction")

    def test_formal_alias(self):
        self.assertEqual(parse_social("Good morning AURIX!").formal_greeting,"good morning")

    def test_no_partial_match_or_punctuation_chaining(self):
        for phrase in ("hello open chrome","hey aurix; shutdown computer","thanks. copy file",
                       "hello! open github", "hello?;","hello!!","profile status","show memories",
                       "explain Python","open chrome","what do you think about my approach to X",
                       "hello\nopen chrome","hello\x00"):
            self.assertIsNone(parse_social(phrase))

    def test_non_string_and_bounded(self):
        for value in (None, 1, [], " "*501+"hello"):
            self.assertIsNone(parse_social(value))

    def test_all_aliases_are_recognized(self):
        for phrase,intent in ALIASES.items():
            self.assertEqual(parse_social(phrase),intent)
            self.assertEqual(parse_social(phrase+"?"),intent)


class TestRotation(unittest.TestCase):
    def test_three_variants_and_cycle(self):
        s=SocialResponseSelector()
        result=[s.next("english","casual") for _ in range(4)]
        self.assertEqual(len(set(result[:3])),3)
        self.assertEqual(result[0],result[3])

    def test_intent_language_and_instance_isolation(self):
        s=SocialResponseSelector()
        first=s.next("english","greeting")
        s.next("hindi","greeting")
        s.next("english","thanks")
        self.assertNotEqual(s.next("english","greeting"),first)
        self.assertEqual(SocialResponseSelector().next("english","greeting"),first)

    def test_concurrent_uniform_rotation(self):
        s=SocialResponseSelector()
        with ThreadPoolExecutor(max_workers=8) as pool:
            values=list(pool.map(lambda _:s.next("english","casual"),range(90)))
        self.assertEqual(sorted(Counter(values).values()),[30,30,30])

    def test_state_bounded(self):
        s=SocialResponseSelector()
        for intent in ALIASES.values():
            for language in ("english","hinglish","hindi"):
                s.next(language,intent.kind)
        self.assertEqual(len(s._positions),15)
        self.assertTrue(all(type(n) is int and 0<=n<3 for n in s._positions.values()))

    def test_unknown_key_rejected_without_state(self):
        s=SocialResponseSelector()
        with self.assertRaises(KeyError):
            s.next("arbitrary","text")
        self.assertEqual(s._positions,{})


class TestHandler(unittest.TestCase):
    def setUp(self):
        self.profile=Mock()
        self.profile.snapshot.return_value=ProfileResult("completed", UserProfile(language="hinglish",address="contextual", humor="off"))
        self.context=Mock()
        self.handler=PersonalizationHandler(self.profile,self.context)

    def test_new_aliases_return_local_speech(self):
        for phrase in ("hey AURIX!","kya haal hai?","shukriya aurix","let's get back to work",
                       "what do you think about my approach?"):
            self.assertIs(type(self.handler.handle(phrase,typed=True)),LocalSpeechResponse)
        self.profile.set.assert_not_called()
        self.profile.reset.assert_not_called()
        self.context.retrieve.assert_not_called()

    def test_rotation_across_aliases(self):
        values=[self.handler.handle(x,typed=True) for x in ("how are you","kya haal hai?","how's it going","how are you")]
        self.assertEqual(len(set(values[:3])),3)
        self.assertEqual(values[0],values[3])

    def test_formal_address(self):
        self.assertIn("Mr. Rathore",self.handler.handle("good morning aurix!",typed=True))
        self.assertIn("Sir",self.handler.handle("hello",typed=True))

    def test_adaptive_respects_detected_language(self):
        self.profile.snapshot.return_value=ProfileResult("completed",UserProfile(language="adaptive",humor="off"))
        self.assertIn("बताइए",self.handler.handle("नमस्कार",typed=True))
        self.assertIn("Bataiye",self.handler.handle("namaste aurix",typed=True))
        self.assertIn("How may I help",self.handler.handle("hey aurix",typed=True))

    def test_disabled_and_spoken_paths_remain_legacy(self):
        self.assertIsNone(PersonalizationHandler().handle("hey aurix",typed=True))
        for flags in ({},{"spoken":True},{"typed":True,"spoken":True},{"typed":1}):
            self.assertIsNone(self.handler.handle("hey aurix",**flags))
        self.profile.snapshot.assert_not_called()

    def test_compound_never_loads_profile(self):
        for phrase in ("hey aurix; open chrome","thank you\nshutdown computer","hello open notepad"):
            self.assertIsNone(self.handler.handle(phrase,typed=True))
        self.profile.snapshot.assert_not_called()

    def test_invalid_whitespace_never_loads_profile(self):
        for phrase in ("\tHey aurix","hey aurix\u00a0","hey aurix\n"):
            self.assertIsInstance(self.handler.handle(phrase,typed=True),MemoryResponse)
        self.profile.snapshot.assert_not_called()

    def test_response_never_online(self):
        online,offline=Mock(),Mock()
        manager=TTSManager(online=online,offline=offline,enabled=True,online_enabled=True)
        for text in ("hello aurix","kya haal hai?","thanks aurix"):
            manager.speak(self.handler.handle(text,typed=True))
        self.assertEqual(offline.speak.call_count,3)
        online.speak.assert_not_called()

    def test_correction_requests_reasoning_no_fake_verdict(self):
        result=self.handler.handle("what do you think about my approach?",typed=True)
        self.assertIn("share",result)
        self.assertNotIn("correct approach",result)

    def test_private_status_not_rotated_or_spoken(self):
        status=self.handler.handle("profile status",typed=True)
        self.assertIsInstance(status,MemoryResponse)
        self.assertEqual(status,self.handler.handle("profile status",typed=True))
        self.profile.snapshot.assert_not_called()

    def test_failed_snapshot_private(self):
        self.profile.snapshot.side_effect=RuntimeError("private")
        self.assertIsInstance(self.handler.handle("hello aurix",typed=True),MemoryResponse)
        self.assertEqual(self.handler._social._positions,{})


if __name__=="__main__":
    unittest.main()
