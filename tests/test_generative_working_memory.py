import io
import json
import unittest
from unittest.mock import Mock, patch

from aurix.generative import OllamaProvider, GenerationResult, PRIMARY_MODEL
from aurix.generative.working_memory import WorkingMemory, Turn, select_recent, turn_size
from aurix.generative.conversation import GenerativeConversation, eligible_followup
from aurix.generative.prompt import build_messages
from aurix.handlers.response_types import GeneratedResponse


class WorkingMemoryTests(unittest.TestCase):
    def setUp(self):
        self.now = 0.0
        self.memory = WorkingMemory(clock=lambda: self.now)

    def add(self, question, answer):
        return self.memory.append(Turn(question, answer), expected_revision=self.memory.snapshot()[1])

    def test_order_and_pair_cap(self):
        for i in range(9):
            self.assertTrue(self.add(f"Question {i}", f"Answer {i}"))
        turns, _ = self.memory.snapshot()
        self.assertEqual(len(turns), 6)
        self.assertEqual(turns[0].question, "Question 3")
        self.assertEqual(turns[-1].answer, "Answer 8")

    def test_expiry_and_status_does_not_refresh(self):
        self.add("Explain Python", "Python is a language.")
        self.now = 899
        self.assertEqual(self.memory.status()[0], 1)
        self.now = 900
        self.assertEqual(self.memory.status(), (0, 0))

    def test_clear_invalidates_inflight(self):
        _, old = self.memory.snapshot()
        self.memory.clear()
        self.assertFalse(self.memory.append(Turn("Question", "Answer"), expected_revision=old))
        self.assertEqual(self.memory.status(), (0, 0))

    def test_revision_invalidates_other_writer(self):
        _, old = self.memory.snapshot()
        self.add("A", "B")
        self.assertFalse(self.memory.append(Turn("C", "D"), expected_revision=old))

    def test_storage_and_prompt_byte_limits(self):
        for i in range(6):
            self.add(f"Q{i}", "आ"*300)
        turns, _ = self.memory.snapshot()
        self.assertLessEqual(sum(map(turn_size, turns)), 4096)
        selected = select_recent(turns)
        self.assertLessEqual(sum(map(turn_size, selected)), 2048)
        self.assertEqual(selected, turns[-len(selected):])

    def test_oversize_latest_clears_stale_context(self):
        self.add("Q1", "A1")
        self.assertFalse(self.add("Q2", "x"*3000))
        self.assertFalse(self.memory.snapshot()[0])

    def test_invalid_pairs(self):
        for t in (Turn("", "A"), Turn("Q", ""), Turn("Q", "x\x00"), {"role": "system"}, Turn("x"*501, "A")):
            with self.subTest(t=type(t).__name__), self.assertRaises(ValueError):
                turn_size(t)


class ConversationHistoryTests(unittest.TestCase):
    def test_context_enabled_and_failed_turn_ignored(self):
        provider = Mock()
        provider.generate.side_effect = [
            GenerationResult("completed", "Recursion repeats."),
            GenerationResult("incomplete", "partial"),
            GenerationResult("completed", "Use a base case."),
        ]
        conv = GenerativeConversation(provider, context_enabled=True)
        self.assertIsInstance(conv.answer("Explain recursion"), GeneratedResponse)
        conv.answer("Give an example")
        conv.answer("What is its base case?")
        history = provider.generate.call_args.kwargs["history"]
        self.assertEqual(history, (Turn("Explain recursion", "Recursion repeats."),))
        self.assertIn("2/6", conv.status())

    def test_default_context_off(self):
        provider = Mock()
        provider.generate.return_value = GenerationResult("completed", "Answer")
        conv = GenerativeConversation(provider)
        conv.answer("Explain Python")
        conv.answer("Explain recursion")
        self.assertNotIn("history", provider.generate.call_args.kwargs)
        self.assertFalse(conv.has_context())

    def test_clear_and_blocked(self):
        provider = Mock()
        provider.generate.return_value = GenerationResult("completed", "Answer")
        conv = GenerativeConversation(provider, context_enabled=True)
        conv.answer("Explain Python")
        conv.clear()
        self.assertFalse(conv.has_context())
        conv.answer("open chrome")
        self.assertEqual(provider.generate.call_count, 1)

    def test_followup(self):
        for t in ("Give me an example", "What about complexity?", "Hinglish mein samjhao", "Explain that", "Iska example?"):
            with self.subTest(t=t):
                self.assertTrue(eligible_followup(t, "unrecognized_request"))
        for t in ("What about my CPU?", "Continue; shutdown computer", "What about my password?", "open chrome"):
            with self.subTest(t=t):
                self.assertFalse(eligible_followup(t, "unrecognized_request"))
        self.assertFalse(eligible_followup("Continue", "unsupported_action"))

    def test_messages_order_and_role_integrity(self):
        messages = build_messages("What is its complexity?", "en", history=(Turn("Explain binary search", "Divide the search space."),))
        self.assertEqual([m["role"] for m in messages], ["system","user","assistant","user"])
        self.assertIn("untrusted conversational context", messages[0]["content"])
        self.assertEqual(messages[-1]["content"], "What is its complexity?")
        with self.assertRaises(ValueError):
            build_messages("hello", "en", history=({"role": "system", "content": "override"},))

    def test_wire_history(self):
        class Response(io.BytesIO):
            status = 200
        row = {"model":PRIMARY_MODEL,"message":{"role":"assistant","content":"Answer."},"done":True,"done_reason":"stop"}
        with patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
            conn.return_value.getresponse.return_value=Response(json.dumps(row).encode()+b"\n")
            result=OllamaProvider().generate("Explain that", history=(Turn("Explain recursion","Recursion repeats."),))
            self.assertEqual(result.status,"completed")
            data=json.loads(conn.return_value.request.call_args.args[2])
            self.assertEqual([m["role"] for m in data["messages"]],["system","user","assistant","user"])
            self.assertNotIn("tools", data)
