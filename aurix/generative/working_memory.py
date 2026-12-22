"""Ephemeral, bounded, paired conversation history. No disk or telemetry."""
from collections import deque
from dataclasses import dataclass
from threading import RLock
from time import monotonic

MAX_PAIRS = 6
MAX_HISTORY_BYTES = 4096
MAX_PROMPT_HISTORY_BYTES = 2048
SESSION_TTL_SECONDS = 900


@dataclass(frozen=True, slots=True)
class Turn:
    question: str
    answer: str


def _valid_text(value, max_chars):
    return (type(value) is str and 0 < len(value) <= max_chars
            and bool(value.strip())
            and all(c.isprintable() or c in "\n\r\t" for c in value))


def turn_size(turn):
    if (type(turn) is not Turn or not _valid_text(turn.question, 500)
            or not _valid_text(turn.answer, 16000)):
        raise ValueError("Invalid conversation pair")
    return len(turn.question.encode("utf-8")) + len(turn.answer.encode("utf-8")) + 32


def select_recent(history, *, byte_budget=MAX_PROMPT_HISTORY_BYTES):
    """Return a contiguous recent suffix; byte cap, not exact tokenizer count."""
    if (type(history) is not tuple or len(history) > MAX_PAIRS
            or type(byte_budget) is not int or not 0 <= byte_budget <= MAX_HISTORY_BYTES):
        raise ValueError("Invalid history budget or container")
    sizes = [turn_size(t) for t in history]
    selected = []
    used = 0
    for turn, size in zip(reversed(history), reversed(sizes)):
        if used + size > byte_budget:
            break
        selected.append(turn)
        used += size
    return tuple(reversed(selected))


class WorkingMemory:
    def __init__(self, *, clock=monotonic):
        self._clock = clock
        self._lock = RLock()
        self._turns = deque(maxlen=MAX_PAIRS)
        self._last = None
        self._revision = 0

    def _clear(self):
        self._turns.clear()
        self._last = None
        self._revision += 1

    def _expire(self, now):
        if self._last is not None and now - self._last >= SESSION_TTL_SECONDS:
            self._clear()

    def clear(self):
        with self._lock:
            self._clear()

    def snapshot(self):
        with self._lock:
            self._expire(self._clock())
            return tuple(self._turns), self._revision

    def append(self, turn, *, expected_revision):
        size = turn_size(turn)
        with self._lock:
            now = self._clock()
            self._expire(now)
            if expected_revision != self._revision:
                return False
            # Do not leave stale previous context if latest answer cannot fit.
            if size > MAX_PROMPT_HISTORY_BYTES:
                self._clear()
                return False
            self._turns.append(turn)
            while sum(turn_size(t) for t in self._turns) > MAX_HISTORY_BYTES:
                self._turns.popleft()
            self._last = now
            self._revision += 1
            return True

    def status(self):
        turns, _ = self.snapshot()
        return len(turns), sum(turn_size(t) for t in turns)
