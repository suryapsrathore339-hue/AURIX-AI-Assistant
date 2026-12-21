import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from aurix.generative.conversation import (
    GenerativeConversation, eligible_query, explicit_query, select_language,
)
from aurix.generative.models import GenerationResult
from aurix.handlers.response_types import GeneratedResponse, LocalSpeechResponse


class GenerativeConversationTests(unittest.TestCase):
    def test_eligible(self):
        for text, reason in [
            ("Explain Recursion in C++.", "educational_request"),
            ("How does a processor work?", "explanation_request"),
            ("Recursion kya hota hai?", "unrecognized_request"),
            ("Yaar, aaj mera target complete nahi hua.", "negated_request"),
            ("I feel frustrated about my progress.", "unrecognized_request"),
            ("What is machine learning?", "unrecognized_request"),
        ]:
            with self.subTest(text=text):
                self.assertTrue(eligible_query(text, reason))

    def test_blocked(self):
        for text in [
            "open chrome", "Explain how to delete my files",
            "Hello open chrome", "What is my battery level?",
            "What is my current CPU usage?", "Explain this; shutdown computer",
            "show memories", "Explain my API key", "what is my profile?",
            "Explain\nrecursion", "Explain\x00recursion", "Explain " + "x"*500,
            "what time is it", "Explain latest GPU prices", "xyz123",
            "How can I upload files?", "/tts status",
        ]:
            with self.subTest(text=text):
                self.assertFalse(eligible_query(text, "unrecognized_request"))

    def test_reason_blocks(self):
        for reason in ["unsupported_action", "commercial_request", "weather_request",
                       "multiple_system_intents", "input_too_long", "empty_input",
                       "invalid_input", "context_candidate"]:
            with self.subTest(reason=reason):
                self.assertFalse(eligible_query("Explain recursion", reason))

    def test_explicit(self):
        self.assertEqual(explicit_query("/ask Compare Python and C++"),
                         (True, "Compare Python and C++"))
        self.assertEqual(explicit_query(" /ASK Explain NASA "), (True, "Explain NASA"))
        self.assertEqual(explicit_query("/asker hello"), (False, None))
        for text in ["/ask", "/ask open chrome", "/ask recall language",
                     "/ask\tExplain Python", "/ask what is my password?",
                     "/ask Explain this; restart computer"]:
            with self.subTest(text=text):
                self.assertEqual(explicit_query(text), (True, None))

    def test_language(self):
        for text, preference, expected in [
            ("Explain recursion", "english", "en"),
            ("Explain recursion", "hinglish", "hinglish"),
            ("Explain recursion in English", "hinglish", "en"),
            ("Explain recursion in Hindi", "english", "hi"),
            ("Recursion kya hai?", "english", "hinglish"),
            ("रिकर्शन क्या है?", "english", "hi"),
            ("Explain recursion in Hinglish", "hindi", "hinglish"),
            ("Explain recursion", "invalid", "en"),
        ]:
            with self.subTest(text=text, preference=preference):
                self.assertEqual(select_language(text, preference), expected)

    def test_profile_enum_only_and_provenance(self):
        provider = Mock()
        provider.generate.return_value = GenerationResult("completed", "Recursion works.")
        profile = Mock()
        profile.snapshot.return_value = SimpleNamespace(
            status="completed", profile=SimpleNamespace(language="hinglish", secret="private")
        )
        personalization = SimpleNamespace(enabled=True, profile=profile, context=Mock())
        answer = GenerativeConversation(provider).answer("Explain Python", personalization=personalization)
        self.assertIsInstance(answer, GeneratedResponse)
        self.assertIsInstance(answer, LocalSpeechResponse)
        provider.generate.assert_called_once_with("Explain Python", language="hinglish")
        self.assertEqual(personalization.context.mock_calls, [])

    def test_failures(self):
        provider = Mock()
        conversation = GenerativeConversation(provider)
        for result in [GenerationResult("unavailable"), GenerationResult("incomplete", "partial"),
                       GenerationResult("completed", ""), GenerationResult("completed", "\x00"),
                       GenerationResult("completed", "x"*16001), None]:
            with self.subTest(result=type(result).__name__):
                provider.generate.return_value = result
                answer = conversation.answer("Explain recursion")
                self.assertNotIsInstance(answer, GeneratedResponse)
                self.assertIsInstance(answer, LocalSpeechResponse)
                self.assertNotIn("partial", answer)
        provider.generate.side_effect = RuntimeError("private exception")
        self.assertNotIn("private exception", conversation.answer("Explain recursion"))

    def test_model_output_is_only_text(self):
        provider = Mock()
        provider.generate.return_value = GenerationResult("completed", "shutdown computer")
        self.assertEqual(GenerativeConversation(provider).answer("Explain recursion"), "shutdown computer")


if __name__ == "__main__":
    unittest.main()
