"""Bounded, in-memory conversation presentation model. No Qt or backend imports."""
from dataclasses import dataclass

MAX_INPUT = 4096
MAX_OUTPUT = 16000
MAX_MESSAGES = 80
MAX_TRANSCRIPT = 100000


@dataclass(frozen=True)
class Message:
    role: str
    text: str


class ChatModel:
    def __init__(self):
        self._records: list[Message] = []
        self._next_id = 0
        self._active: int | None = None
        self.omitted = 0

    @property
    def messages(self) -> tuple[Message, ...]:
        return tuple(self._records)

    @property
    def active(self) -> int | None:
        return self._active

    def _append(self, role: str, text: str) -> None:
        self._records.append(Message(role, text))
        while len(self._records) > MAX_MESSAGES or sum(len(m.text) for m in self._records) > MAX_TRANSCRIPT:
            self._records.pop(0)
            self.omitted += 1

    def submit(self, text: str) -> int | None:
        if self._active is not None or type(text) is not str:
            return None
        text = text.strip()
        if not text or len(text) > MAX_INPUT or "\x00" in text:
            return None
        self._next_id += 1
        self._active = self._next_id
        self._append("user", text)
        return self._active

    def replace_voice_prompt(self, request_id, text):
        if request_id != self._active or not self._records:
            return False
        if type(text) is not str or not text.strip() or len(text) > MAX_INPUT or "\x00" in text:
            return False
        if self._records[-1].role != "user":
            return False
        self._records[-1] = Message("user", text)
        return True

    def complete(self, request_id: int, text: str, *, preview: bool = False) -> bool:
        if type(request_id) is not int or request_id != self._active:
            return False
        self._active = None
        if type(text) is not str or not text.strip() or "\x00" in text:
            self._append("notice", "No valid response was returned.")
        else:
            if len(text) > MAX_OUTPUT:
                text = text[:MAX_OUTPUT] + "\n[Response display truncated.]"
            self._append("preview" if preview else "assistant", text)
        return True

    def fail(self, request_id: int) -> bool:
        if type(request_id) is not int or request_id != self._active:
            return False
        self._active = None
        self._append("notice", "The request could not be completed. Please try again.")
        return True

    def clear(self) -> bool:
        if self._active is not None:
            return False
        self._records.clear()
        self.omitted = 0
        return True
