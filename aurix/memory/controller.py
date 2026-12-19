"""Opt-in boundary for explicit, typed memory operations only."""
from pathlib import Path
from threading import Lock
from time import monotonic

from .models import (
    MemoryRecord, MemoryResult, MemoryValidationError, MemoryConflict, MemoryNotFound,
    MemoryStorageError,
)
from .store import MemoryStore
from .search import keyword_expression, prefix_bounds
from .validation import validate_key, validate_value, validate_kind, validate_limit

_OPERATIONS = {
    "status": frozenset(),
    "remember": frozenset(("key", "value", "kind")),
    "recall": frozenset(("key",)),
    "update": frozenset(("key", "value", "kind")),
    "forget": frozenset(("key",)),
    "search": frozenset(("query", "kind", "limit")),
    "prefix": frozenset(("query", "kind", "limit")),
    "list": frozenset(("kind", "limit")),
}
_CONFIRM_SECONDS = 60.0
_MAX_RESULTS = 20

class MemoryController:
    """Trusted application code supplies configuration, provenance and confirm.

    Access flags are not authentication tokens; do not derive them from command
    text, memory content, ML guesses or speech recovery.
    """
    def __init__(self, db_path, *, enabled=False, confirm=None, clock=monotonic):
        if type(enabled) is not bool:
            raise MemoryValidationError("Memory opt-in must be a boolean.")
        if not isinstance(db_path, (str, Path)) or not str(db_path).strip() or str(db_path) == ":memory:":
            raise MemoryValidationError("Explicit configured memory path required.")
        self._path = Path(db_path).absolute()
        self._enabled = enabled
        self._confirm = confirm
        self._clock = clock
        self._store = None
        self._init_lock = Lock()
        self._confirm_lock = Lock()

    @property
    def enabled(self):
        return self._enabled

    def _get_store(self):
        with self._init_lock:
            if self._store is None:
                self._store = MemoryStore(self._path)
            return self._store

    def _authorize(self, prompt):
        if not callable(self._confirm):
            return "cancelled"
        if not self._confirm_lock.acquire(blocking=False):
            return "cancelled"
        try:
            started = self._clock()
            accepted = self._confirm(prompt)
            elapsed = self._clock() - started
            if not 0 <= elapsed < _CONFIRM_SECONDS:
                return "expired"
            return "authorized" if accepted is True else "cancelled"
        except (Exception, KeyboardInterrupt):
            return "cancelled"
        finally:
            self._confirm_lock.release()

    def _confirmation_result(self, prompt):
        status = self._authorize(prompt)
        if status == "authorized":
            return None
        return MemoryResult(status, reason=(
            "Confirmation expired." if status == "expired" else "Confirmation required."
        ))

    def recall_many(self, keys, *, typed=False, spoken=False):
        """Trusted caller API; same explicit provenance and opt-in as recall."""
        if typed is not True or spoken is not False:
            return MemoryResult("rejected", reason="Explicit typed input required.")
        if not self._enabled:
            return MemoryResult("disabled", reason="Persistent memory is not enabled.")
        try:
            if type(keys) not in (tuple, list) or not 1 <= len(keys) <= _MAX_RESULTS:
                raise MemoryValidationError("Invalid memory key batch.")
            keys = tuple(validate_key(key) for key in keys)
            return MemoryResult("completed", self._get_store().get_many(keys))
        except MemoryValidationError:
            return MemoryResult("rejected", reason="Invalid memory parameters.")
        except (MemoryStorageError, OSError):
            return MemoryResult("unavailable", reason="Local memory storage unavailable.")

    def execute(self, operation, *, typed=False, spoken=False,
                key=None, value=None, kind=None, query=None, limit=None, expected_record=None):
        if typed is not True or spoken is not False:
            return MemoryResult("rejected", reason="Explicit typed input required.")
        if type(operation) is not str or operation not in _OPERATIONS:
            return MemoryResult("rejected", reason="Unsupported memory operation.")
        # Optional trusted snapshot guard, never part of the command grammar.
        if expected_record is not None and (
            operation not in ("update", "forget") or type(expected_record) is not MemoryRecord
        ):
            return MemoryResult("rejected", reason="Invalid expected record.")
        supplied = {name for name, val in (
            ("key", key), ("value", value), ("kind", kind),
            ("query", query), ("limit", limit)
        ) if val is not None}
        if not supplied <= _OPERATIONS[operation]:
            return MemoryResult("rejected", reason="Unexpected memory parameters.")
        if operation == "status":
            return MemoryResult("enabled" if self._enabled else "disabled")
        if not self._enabled:
            return MemoryResult("disabled", reason="Persistent memory is not enabled.")
        try:
            if operation in ("remember", "recall", "update", "forget"):
                key = validate_key(key)
            if operation in ("remember", "update"):
                value = validate_value(value)
            if kind is not None:
                kind = validate_kind(kind)
            if operation in ("search", "prefix", "list"):
                limit = 10 if limit is None else validate_limit(limit)
                if limit > _MAX_RESULTS:
                    raise MemoryValidationError("Too many memory results requested.")
            if operation == "search":
                keyword_expression(query)
            elif operation == "prefix":
                prefix_bounds(query)
            if operation == "remember":
                kind = "fact" if kind is None else kind
                # Do not initialize a database on a cancelled first write.
                cancelled = self._confirmation_result(
                    f"Save memory [{kind}] {key!r} = {value!r} to local storage?"
                )
                if cancelled is not None:
                    return cancelled
                row = self._get_store().create(key, value, kind)
                return MemoryResult("completed", (row,))
            store = self._get_store()
            if operation == "recall":
                row = store.get(key)
                return MemoryResult("completed", (row,)) if row else MemoryResult("not_found")
            if operation == "list":
                return MemoryResult("completed", store.list_records(kind=kind, limit=limit))
            if operation == "search":
                return MemoryResult("completed", store.search(query, kind=kind, limit=limit))
            if operation == "prefix":
                return MemoryResult("completed", store.search_prefix(query, kind=kind, limit=limit))
            current = store.get(key)
            # Reject changes between the caller's validation and our own read,
            # before prompting. Store revision/generation checks still protect
            # the interval during confirmation.
            if expected_record is not None and current != expected_record:
                return MemoryResult("conflict", reason="Memory changed; retry explicitly.")
            if current is None:
                return MemoryResult("not_found")
            if operation == "update":
                kind = current.kind if kind is None else kind
                prompt = (f"Update memory {key!r} from [{current.kind}] {current.value!r} "
                          f"to [{kind}] {value!r}?")
            else:
                prompt = f"Forget memory [{current.kind}] {key!r} = {current.value!r}?"
            cancelled = self._confirmation_result(prompt)
            if cancelled is not None:
                return cancelled
            if operation == "update":
                row = store.update(key, value, kind=kind,
                                   expected_revision=current.revision,
                                   expected_generation=current.generation)
                return MemoryResult("completed", (row,))
            store.delete(key, expected_revision=current.revision,
                         expected_generation=current.generation)
            # Do not echo a deleted memory's contents.
            return MemoryResult("completed")
        except MemoryValidationError:
            return MemoryResult("rejected", reason="Invalid or sensitive memory parameters.")
        except MemoryConflict:
            return MemoryResult("conflict", reason="Memory already exists or changed; retry explicitly.")
        except MemoryNotFound:
            return MemoryResult("not_found")
        except (MemoryStorageError, OSError):
            return MemoryResult("unavailable", reason="Local memory storage unavailable.")
