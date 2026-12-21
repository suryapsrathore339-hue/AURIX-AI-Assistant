import io
import json
from unittest.mock import patch
import unittest

from aurix.generative import GenerationConfig, OllamaProvider, PRIMARY_MODEL
from aurix.generative.prompt import build_messages


class FakeResponse(io.BytesIO):
    status = 200


def chunk(content="", **extra):
    return {"model": PRIMARY_MODEL, "message": {
        "role": "assistant", "content": content}, "done": False, **extra}


def finish(**extra):
    return chunk(**{"done": True, "done_reason": "stop",
                    "eval_count": 10, "eval_duration": 200000000, **extra})


def respond(*rows, status=200):
    response = FakeResponse(b"".join(
        json.dumps(row, ensure_ascii=False).encode("utf8") + b"\n"
        for row in rows))
    response.status = status
    return response


class TestGenerativeProvider(unittest.TestCase):
    def test_config(self):
        for kwargs in [{'model': 'cloud'}, {'model': 'https://x'}, {'model': []}, {'num_ctx': 16384}, {'num_ctx': True}, {'num_predict': 0}, {'temperature': float('nan')}, {'temperature': True}, {'timeout_seconds': float('inf')}, {'timeout_seconds': 0}]:
            with self.subTest(case=(kwargs,)):
                with self.assertRaises(ValueError):
                    GenerationConfig(**kwargs)

    def test_language(self):
        for language in ['en', 'hinglish', 'hi']:
            with self.subTest(case=(language,)):
                messages = build_messages("hello", language)
                assert messages[0]["role"] == "system"
                assert messages[1] == {"role": "user", "content": "hello"}
                assert "Never invent" in messages[0]["content"]

    def test_invalid_input(self):
        for text,language in [('', 'en'), ('  ', 'en'), ('x' * 2001, 'en'), ('hey', 'de'), ('x\x00', 'en'), (22, 'en'), ('hi', [])]:
            with self.subTest(case=(text,language,)):
                with patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
                    assert OllamaProvider().generate(text, language=language).status == "invalid"
                    conn.assert_not_called()

    def test_success(self):
        with patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
            conn.return_value.getresponse.return_value = respond(
                chunk("नमस्ते"), chunk(" Sir"), finish())
            result = OllamaProvider().generate("hello", language="hi")
            assert result.status == "completed"
            assert result.text == "नमस्ते Sir"
            assert result.output_tokens == 10
            assert result.tokens_per_second == 50
            assert result.first_token_seconds is not None
            conn.assert_called_once_with("127.0.0.1", 11434, timeout=30.0)
            method, path, body, headers = conn.return_value.request.call_args.args
            assert (method, path) == ("POST", "/api/chat")
            payload = json.loads(body)
            assert payload["stream"] and not payload["think"]
            assert "tools" not in payload
            assert payload["options"]["num_ctx"] == 4096
            conn.return_value.close.assert_called_once()

    def test_bad_stream(self):
        for rows in [[chunk('partial')], [chunk('x', model='other'), finish()], [chunk('x', message={'content': 'x', 'tool_calls': [{}]}), finish()], [chunk(message={'content': 'x', 'thinking': 'unexpected'}), finish()], [chunk(message={'content': 123}), finish()], [chunk('x\x00'), finish()], [chunk('x'), finish(eval_count=-1)], [chunk('x', done='true')], [{'error': 'bad'}], [chunk('a' * 17000), finish()], [chunk('a' * 70000), finish()]]:
            with self.subTest(case=(rows,)):
                with patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
                    conn.return_value.getresponse.return_value = respond(*rows)
                    result = OllamaProvider().generate("hello")
                    assert result.status == "invalid_response"
                    assert not result.text

    def test_incomplete(self):
        for rows in [[chunk('unfinished'), finish(done_reason='length')], [finish()], [chunk('x'), finish(done_reason='unexpected')]]:
            with self.subTest(case=(rows,)):
                with patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
                    conn.return_value.getresponse.return_value = respond(*rows)
                    result = OllamaProvider().generate("hello")
                    assert result.status == "incomplete"
                    assert not result.text

    def test_status(self):
        for status in [301, 404, 503]:
            with self.subTest(case=(status,)):
                with patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
                    conn.return_value.getresponse.return_value = respond(status=status)
                    assert OllamaProvider().generate("hello").status == "unavailable"
                    conn.return_value.request.assert_called_once()

    def test_server_down(self):
        with patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
            conn.return_value.request.side_effect = ConnectionRefusedError
            assert OllamaProvider().generate("hello").status == "unavailable"

    def test_malformed_json(self):
        with patch("aurix.generative.provider.http.client.HTTPConnection") as conn:
            conn.return_value.getresponse.return_value = FakeResponse(b"bad json\n")
            assert OllamaProvider().generate("hello").status == "invalid_response"

if __name__ == "__main__":
    unittest.main()
