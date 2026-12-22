"""Local-only Ollama chat transport, bounded streamed text and metrics."""
import http.client
import json
from time import perf_counter

from .models import GenerationConfig, GenerationResult
from .prompt import build_messages

_MAX_LINE = 65536
_MAX_BYTES = 2 * 1024 * 1024
_MAX_TEXT = 16000


class ProtocolError(Exception):
    pass


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ProtocolError("Duplicate JSON key")
        result[key] = value
    return result


def _invalid_constant(value):
    raise ProtocolError("Non-finite JSON number")


def _integer(data, key):
    value = data.get(key, 0)
    if type(value) is not int or not 0 <= value <= 10**15:
        raise ProtocolError("Invalid model metrics")
    return value


class OllamaProvider:
    """No proxies, redirects, cloud models, actions or logging of user text."""

    def __init__(self, config: GenerationConfig | None = None):
        self.config = config if config is not None else GenerationConfig()

    def generate(self, text: str, *, language: str = "en", history=()) -> GenerationResult:
        cfg = self.config
        try:
            messages = build_messages(text, language, history=history,
                                      history_byte_budget=min(2048, cfg.num_ctx // 2))
        except ValueError:
            return GenerationResult("invalid", reason="Invalid input or language", model=cfg.model)

        return self._request(messages)

    def generate_plan(self, text: str) -> GenerationResult:
        from aurix.executive.planner import build_plan_messages
        try:
            messages = build_plan_messages(text)
        except ValueError:
            return GenerationResult("invalid", reason="Outside diagnostic scope", model=self.config.model)
        return self._request(messages, planning=True)

    def _request(self, messages, *, planning=False):
        cfg = self.config
        payload = {
            "model": cfg.model,
            "messages": messages,
            "stream": True,
            "think": False,
            "keep_alive": f"{cfg.keep_alive_minutes}m",
            "options": {
                "num_ctx": cfg.num_ctx,
                "num_predict": min(cfg.num_predict, 128) if planning else cfg.num_predict,
                "temperature": 0.0 if planning else cfg.temperature,
                "top_p": 0.9,
                "repeat_penalty": 1.1,
            },
        }
        started = perf_counter()
        first = None
        chunks = []
        text_size = total_bytes = 0
        connection = None
        try:
            connection = http.client.HTTPConnection(
                "127.0.0.1", 11434, timeout=cfg.timeout_seconds
            )
            connection.request("POST", "/api/chat",
                               json.dumps(payload).encode("utf-8"),
                               {"Content-Type": "application/json"})
            with connection.getresponse() as response:
                if response.status != 200:
                    return GenerationResult(
                        "unavailable", reason=f"Local inference HTTP {response.status}",
                        model=cfg.model, latency_seconds=perf_counter() - started,
                    )
                while True:
                    # Socket timeout bounds individual blocking reads; this
                    # elapsed-time guard is checked between reads.
                    if perf_counter() - started > cfg.timeout_seconds:
                        raise TimeoutError
                    line = response.readline(_MAX_LINE + 1)
                    if perf_counter() - started > cfg.timeout_seconds:
                        raise TimeoutError
                    if not line:
                        raise ProtocolError("Stream ended before completion")
                    total_bytes += len(line)
                    if len(line) > _MAX_LINE or total_bytes > _MAX_BYTES:
                        raise ProtocolError("Response exceeds size limit")
                    if not line.strip():
                        continue
                    data = json.loads(line.decode("utf-8"), object_pairs_hook=_unique_object,
                                      parse_constant=_invalid_constant)
                    if not isinstance(data, dict) or data.get("error"):
                        raise ProtocolError("Invalid or failed response")
                    if data.get("model") != cfg.model:
                        raise ProtocolError("Unexpected model")
                    msg = data.get("message")
                    if not isinstance(msg, dict):
                        raise ProtocolError("Invalid message")
                    if msg.get("role") != "assistant":
                        raise ProtocolError("Unexpected message role")
                    if msg.get("tool_calls") or msg.get("images"):
                        raise ProtocolError("Unsupported response type")
                    if msg.get("thinking"):
                        raise ProtocolError("Unexpected thinking output")
                    content = msg.get("content", "")
                    if type(content) is not str:
                        raise ProtocolError("Invalid content")
                    if any(not ch.isprintable() and ch not in "\n\r\t" for ch in content):
                        raise ProtocolError("Non-printable content")
                    if first is None and content.strip():
                        first = perf_counter() - started
                    text_size += len(content)
                    if text_size > _MAX_TEXT:
                        raise ProtocolError("Text limit exceeded")
                    chunks.append(content)
                    if type(data.get("done")) is not bool:
                        raise ProtocolError("Invalid completion marker")
                    if data.get("done") is True:
                        elapsed = perf_counter() - started
                        if elapsed > cfg.timeout_seconds:
                            raise TimeoutError
                        count = _integer(data, "eval_count")
                        duration = _integer(data, "eval_duration")
                        speed = count * 1e9 / duration if duration else 0.0
                        stop = data.get("done_reason")
                        answer = "".join(chunks).strip()
                        complete = stop == "stop" and bool(answer)
                        return GenerationResult(
                            "completed" if complete else "incomplete",
                            answer if complete else "",
                            "" if complete else "Generation did not complete normally",
                            cfg.model, elapsed, first, count, speed,
                            stop if stop in ("stop", "length") else "unknown",
                        )
        except (OSError, http.client.HTTPException):
            return GenerationResult("unavailable", reason="Local inference unavailable or timed out",
                                    model=cfg.model, latency_seconds=perf_counter() - started)
        except (ValueError, UnicodeError, ProtocolError, RecursionError):
            return GenerationResult("invalid_response", reason="Invalid local inference response",
                                    model=cfg.model, latency_seconds=perf_counter() - started)
        finally:
            if connection is not None:
                try:
                    connection.close()
                except OSError:
                    pass
