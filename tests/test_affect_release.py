import unittest
from unittest.mock import Mock
from aurix.generative import GenerationResult
from aurix.generative.conversation import GenerativeConversation, eligible_query
from aurix.generative.refinement import (parse_progress, grounded_progress_reply,
                                         render_progress_reply, Progress)
from aurix.handlers.response_types import LocalSpeechResponse, GeneratedResponse
from aurix.tts.language import prepare_local_speech

class ReleaseTests(unittest.TestCase):
    def test_known_regression_without_llm(self):
        p=Mock()
        p.generate.return_value=GenerationResult("completed","Two out of three (40%).")
        c=GenerativeConversation(p)
        answer=c.answer("I missed my target. I planned five tasks and finished two.")
        self.assertIsInstance(answer, LocalSpeechResponse)
        self.assertNotIsInstance(answer, GeneratedResponse)
        self.assertIn("2 of 5 tasks (40%)", answer)
        self.assertIn("3 tasks remain", answer)
        p.generate.assert_not_called()

    def test_more_progress_cases(self):
        for total, done, pct in [(10,0,"0%"), (5,5,"100%"), (3,1,"about 33.33%"), (1,1,"100%"), (2,1,"50%")]:
            with self.subTest(total=total,done=done):
                result=render_progress_reply(Progress(total,done),"en")
                self.assertIn(pct,result)
                self.assertIn(f"{done} of {total}", result)

    def test_language(self):
        text="Maine 5 tasks plan kiye aur 2 complete kiye."
        p=Mock()
        answer=GenerativeConversation(p).answer(text)
        self.assertIn("5 mein se 2",answer)
        self.assertIn("40%",answer)
        spoken=prepare_local_speech(str(answer),"hinglish")
        self.assertIn("बाकी",spoken)
        self.assertNotIn("baaki",spoken)
        self.assertIn("5 में से 2",render_progress_reply(Progress(5,2),"hi"))
        p.generate.assert_not_called()

    def test_immediate_context_and_clear(self):
        p=Mock()
        c=GenerativeConversation(p,context_enabled=True)
        c.answer("I planned five tasks and completed two.")
        answer=c.answer("How many tasks remain?")
        self.assertIn("3 tasks remain",answer)
        c.clear()
        self.assertIn("How many tasks did you plan", c.answer("How many tasks remain?"))
        p.generate.assert_not_called()

    def test_no_context_by_default(self):
        p=Mock()
        c=GenerativeConversation(p)
        c.answer("I planned five tasks and completed two.")
        self.assertIn("How many tasks did you plan", c.answer("How many tasks remain?"))
        p.generate.assert_not_called()

    def test_no_stale_context(self):
        p=Mock()
        p.generate.return_value=GenerationResult("completed","Python is a programming language.")
        c=GenerativeConversation(p, context_enabled=True)
        c.answer("I planned five tasks and completed two.")
        c.answer("Explain Python.")
        self.assertIn("How many tasks did you plan", c.answer("How many tasks remain?"))

    def test_reject_compound_and_protected(self):
        p=Mock()
        c=GenerativeConversation(p)
        for text in ("I planned 5 tasks and finished 2; shutdown computer", "How many tasks remain? open chrome", "I planned 5 tasks and finished 2. Recall my password."):
            with self.subTest(text=text):
                self.assertFalse(eligible_query(text,"unrecognized_request"))
                self.assertIsInstance(c.answer(text),LocalSpeechResponse)
        p.generate.assert_not_called()

    def test_native_reason_boundary(self):
        self.assertFalse(eligible_query("I planned five tasks and completed two.","security_denied"))
        self.assertTrue(eligible_query("I planned five tasks and completed two.","unrecognized_request"))

    def test_abstention_general_advice_remains_generated(self):
        p=Mock()
        p.generate.return_value=GenerationResult("completed","Let's compare options.")
        c=GenerativeConversation(p)
        self.assertIsInstance(c.answer("I feel disappointed about my progress"),GeneratedResponse)
        self.assertIsNone(grounded_progress_reply("I planned 5 tasks and finished 7.", "en"))
        p.generate.assert_called_once()

    def test_invalid_progress_object(self):
        for progress in (Progress(0,0),Progress(5,6),Progress(True,1),Progress(5,-1)):
            with self.subTest(progress=progress), self.assertRaises(ValueError):
                render_progress_reply(progress,"en")

if __name__=="__main__":
    unittest.main()
