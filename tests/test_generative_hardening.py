import io
import json
import unittest
from unittest.mock import Mock, patch

from aurix.generative import GenerationConfig, GenerationResult, OllamaProvider, PRIMARY_MODEL
from aurix.generative.conversation import GenerativeConversation
from aurix.generative.prompt import build_messages
from aurix.handlers.response_types import GeneratedResponse, LocalSpeechResponse


class FakeResponse(io.BytesIO):
    status = 200


def valid_row():
    return {"model": PRIMARY_MODEL, "message": {"role": "assistant", "content": "Answer."},
            "done": True, "done_reason": "stop", "eval_count": 4, "eval_duration": 100000000}


class HardeningTests(unittest.TestCase):
    def test_residency_bound(self):
        for value in [-1, 16, True, "5", None]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                GenerationConfig(keep_alive_minutes=value)
        for value in [0, 5, 15]:
            with self.subTest(value=value):
                with patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
                    conn.return_value.getresponse.return_value = FakeResponse(json.dumps(valid_row()).encode() + b"\n")
                    result = OllamaProvider(GenerationConfig(keep_alive_minutes=value)).generate("hello")
                    self.assertEqual(result.status, "completed")
                    payload = json.loads(conn.return_value.request.call_args.args[2])
                    self.assertEqual(payload["keep_alive"], f"{value}m")
                    self.assertNotIn("tools", payload)

    def test_missing_metadata(self):
        for key in ["model", "message", "done"]:
            row = valid_row()
            del row[key]
            with self.subTest(key=key), patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
                conn.return_value.getresponse.return_value = FakeResponse(json.dumps(row).encode() + b"\n")
                self.assertEqual(OllamaProvider().generate("hello").status, "invalid_response")
        row = valid_row()
        del row["message"]["role"]
        with patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
            conn.return_value.getresponse.return_value = FakeResponse(json.dumps(row).encode() + b"\n")
            self.assertEqual(OllamaProvider().generate("hello").status, "invalid_response")

    def test_duplicate_and_nonfinite_and_nested(self):
        for raw in [b'{"done":false,"done":true}\n', b'{"extra":NaN}\n',
                    b'{"extra":Infinity}\n', b'['*1500 + b']'*1500 + b'\n']:
            with self.subTest(size=len(raw)), patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
                conn.return_value.getresponse.return_value = FakeResponse(raw)
                result = OllamaProvider().generate("hello")
                self.assertEqual(result.status, "invalid_response")
                self.assertFalse(result.text)

    def test_elapsed_budget(self):
        with patch("aurix.generative.provider.http.client.HTTPConnection") as conn, patch(
            "aurix.generative.provider.perf_counter", side_effect=[0, 0.1, 31, 31]
        ):
            conn.return_value.getresponse.return_value = FakeResponse(json.dumps(valid_row()).encode()+b"\n")
            result = OllamaProvider().generate("hello")
            self.assertEqual(result.status, "unavailable")
            self.assertFalse(result.text)
            conn.return_value.close.assert_called_once()

    def test_close_failure_does_not_mask_result(self):
        with patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
            conn.return_value.getresponse.return_value = FakeResponse(json.dumps(valid_row()).encode()+b"\n")
            conn.return_value.close.side_effect = OSError("close failed")
            self.assertEqual(OllamaProvider().generate("hello").status, "completed")

    def test_direct_advisory_rejects(self):
        provider = Mock()
        conversation = GenerativeConversation(provider)
        for text in ["open chrome", "show memories", "Explain Python; shutdown computer",
                     "what is my API key?", "", "x"*501, "Explain\nPython"]:
            with self.subTest(text=text):
                result = conversation.answer(text)
                self.assertIsInstance(result, LocalSpeechResponse)
                self.assertNotIsInstance(result, GeneratedResponse)
        provider.generate.assert_not_called()

    def test_prompt_contract(self):
        prompt = build_messages("Aaj target complete nahi hua.", "hinglish")
        self.assertIn("Roman-script", prompt[0]["content"])
        self.assertIn("Never invent", prompt[0]["content"])
        self.assertIn("without assuming hidden emotions", prompt[0]["content"])
        self.assertEqual(prompt[1]["content"], "Aaj target complete nahi hua.")


if __name__ == "__main__":
    unittest.main()
