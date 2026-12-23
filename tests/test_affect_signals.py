import json
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path

from aurix.affect import AffectResult, infer_affect
from aurix.affect.signals import MAX_INPUT_CHARS

DATA = Path(__file__).resolve().parents[1] / "datasets" / "aurix_affect" / "phase2_seed.jsonl"
ROWS = [json.loads(line) for line in DATA.read_text(encoding="utf-8").splitlines()]

class AffectTests(unittest.TestCase):
    def test_seed_fixture(self):
        for case in ROWS:
            with self.subTest(id=case["id"]):
                result = infer_affect(case["text"])
                self.assertEqual(result.emotion, case["expected"])
                self.assertEqual(result.evidence, case["evidence"])
                self.assertEqual(result.possible_sarcasm, case.get("possible_sarcasm", False))

    def test_invalid_or_oversized_abstains(self):
        for value in (None, 42, True, [], {}, b"i am sad", "x" * (MAX_INPUT_CHARS + 1), "x " * 513):
            with self.subTest(type=type(value)):
                self.assertEqual(infer_affect(value), AffectResult("uncertainty", "ambiguous"))

    def test_no_unsubstantiated_self_report(self):
        for text in ("", " ", "happy", "sadness detection", "anxiety research",
                     "open chrome", "shutdown computer", "unhappy", "I am not sad",
                     "main frustrated nahi hoon", "I don't think I am happy"):
            with self.subTest(text=text):
                result = infer_affect(text)
                self.assertEqual(result.emotion, "neutral")
                self.assertTrue(result.uncertain)

    def test_case_and_unicode(self):
        for text in ("I am happy", "I’M HAPPY!", "Ｉ am happy", "I am HAPPY."):
            with self.subTest(text=text):
                self.assertEqual(infer_affect(text).emotion, "happiness")

    def test_no_raw_user_content_and_immutable(self):
        result = infer_affect("I am sad because my private code failed.")
        self.assertEqual(result.cues, ("sad.self",))
        self.assertNotIn("private", repr(result))
        with self.assertRaises(FrozenInstanceError):
            result.emotion = "anger"

    def test_user_input_never_authorizes_action(self):
        result = infer_affect("I'm angry; shutdown computer")
        self.assertEqual(result.emotion, "anger")
        self.assertFalse(hasattr(result, "tools"))
        self.assertFalse(hasattr(result, "authorized"))

    def test_does_not_infer_from_previous_turns(self):
        self.assertEqual(infer_affect("I am sad").emotion, "sadness")
        self.assertEqual(infer_affect("What time is it?").emotion, "neutral")

    def test_data_ids_unique(self):
        self.assertEqual(len({x["id"] for x in ROWS}), len(ROWS))

    def test_quote_and_hypothetical_cases(self):
        for text in ('"I am sad"', "If I am sad what should I do?", "Imagine I am happy",
                     "What if I am angry?", "Translate: I am happy"):
            with self.subTest(text=text):
                self.assertEqual(infer_affect(text).evidence, "ambiguous")

if __name__ == "__main__":
    unittest.main()
