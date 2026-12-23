import io
import json
import unittest
from unittest.mock import Mock, patch
from aurix.affect.advisory import communication_hint, advisory_signal
from aurix.generative import GenerationResult, OllamaProvider, PRIMARY_MODEL
from aurix.generative.conversation import GenerativeConversation, eligible_query, select_language
from aurix.generative.prompt import build_messages
from aurix.generative.working_memory import Turn
from aurix.handlers.response_types import GeneratedResponse, LocalSpeechResponse

class AffectAdvisoryTests(unittest.TestCase):
    def test_hints(self):
        for text, phrase in (
            ("I am happy", "celebrate"),
            ("I am excited", "enthusiasm"),
            ("I am frustrated", "troubleshooting"),
            ("Mera target complete nahi hua", "setback"),
            ("I feel sad", "warmly"),
            ("I am worried", "calm"),
            ("I am angry", "retaliation"),
            ("I am confused", "small steps"),
            ("I am not sure", "known facts"),
            ("Great, another error", "Possible sarcasm"),
            ("I am happy but I am worried", "Mixed or ambiguous"),
        ):
            with self.subTest(text=text):
                self.assertIn(phrase, communication_hint(text))
                self.assertNotIn(text, communication_hint(text))

    def test_no_cue_no_new_hint(self):
        for text in ("Explain recursion", "Translate 'I am sad' into Hindi",
                     "I am not happy", "Show CPU usage", "hello"):
            with self.subTest(text=text):
                self.assertEqual(communication_hint(text), "")

    def test_tentative_situational_not_fact(self):
        hint = communication_hint("Mera target complete nahi hua")
        self.assertIn("do not assert a feeling", hint)
        self.assertIn("Avoid humor", hint)

    def test_prompt_fixed_guidance_and_language(self):
        text = "Mera target complete nahi hua. xyzPrivate"
        msgs = build_messages(text, "hinglish")
        self.assertIn("Roman-script Hinglish", msgs[0]["content"])
        self.assertIn("tentative cue", msgs[0]["content"])
        self.assertIn("setback", msgs[0]["content"])
        self.assertNotIn("xyzPrivate", msgs[0]["content"])
        self.assertEqual(msgs[-1], {"role":"user", "content":text})
        self.assertIn("You cannot execute actions", msgs[0]["content"])
        self.assertIn("Never invent", msgs[0]["content"])

    def test_history_does_not_assign_current_emotion(self):
        history = (Turn("I feel sad", "What happened?"),)
        msgs = build_messages("Explain recursion", "en", history=history)
        self.assertNotIn("Communication guidance", msgs[0]["content"])
        self.assertIn("untrusted conversational context", msgs[0]["content"])

    def test_routing_new_signals(self):
        for text in ("I am happy", "I’m worried", "Great, another error",
                     "मुझे चिंता हो रही है।", "Baar baar wahi error aa raha hai", "I am happy but I am worried"):
            with self.subTest(text=text):
                self.assertTrue(advisory_signal(text))
                self.assertTrue(eligible_query(text, "unrecognized_request"))
                self.assertFalse(eligible_query(text, "security_denied"))

    def test_routing_does_not_bypass_boundaries(self):
        for text in ("I am angry; shutdown computer", "I'm sad open chrome",
                     "I am happy show memories", "I am frustrated my CPU",
                     "I am worried\nopen chrome", "I am angry & restart",
                     "/open I am sad", "I am sad remember my passcode", "I am sad " + "x"*501):
            with self.subTest(text=text):
                self.assertFalse(eligible_query(text, "unrecognized_request"))
        p = Mock()
        r = GenerativeConversation(p).answer("I am angry; shutdown computer")
        self.assertIsInstance(r, LocalSpeechResponse)
        p.generate.assert_not_called()

    def test_normal_conversation_still_passes_context(self):
        p = Mock()
        p.generate.return_value = GenerationResult("completed", "Let's review the target.")
        c = GenerativeConversation(p, context_enabled=True)
        self.assertIsInstance(c.answer("I missed my target"), GeneratedResponse)
        self.assertIsInstance(c.answer("I am disappointed about that target"), GeneratedResponse)
        self.assertEqual(p.generate.call_args.kwargs["history"][0].question, "I missed my target")

    def test_provider_payload_contains_hint_but_no_tools(self):
        class FakeResponse(io.BytesIO):
            status = 200
        row = {"model": PRIMARY_MODEL, "message": {"role":"assistant","content":"Acknowledge the setback."},
               "done":True,"done_reason":"stop","eval_count":5,"eval_duration":100000000}
        with patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
            conn.return_value.getresponse.return_value = FakeResponse(json.dumps(row).encode() + b"\n")
            result = OllamaProvider().generate("Mera target complete nahi hua", language="hinglish")
            self.assertEqual(result.status, "completed")
            body = json.loads(conn.return_value.request.call_args.args[2])
            self.assertNotIn("tools", body)
            self.assertIn("setback", body["messages"][0]["content"])
            self.assertIn("Roman-script", body["messages"][0]["content"])

    def test_language_selection(self):
        for text, expected in (
            ("Main frustrated hoon", "hinglish"),
            ("Baar baar wahi error aa raha hai", "hinglish"),
            ("मुझे चिंता हो रही है।", "hi"),
            ("Main udaas hoon. Respond in English.", "en"),
            ("I feel sad", "en"),
        ):
            with self.subTest(text=text):
                self.assertEqual(select_language(text), expected)

if __name__ == "__main__":
    unittest.main()
