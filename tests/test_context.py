
import pytest

from dataclasses import FrozenInstanceError

from aurix.intelligence.context import (
    ContextManager,
    ContextEntry,
    ContextResolution,
    CONTEXT_COMMANDS,
    FOLLOW_UP_PHRASES,
)

from aurix.intelligence.entities import (
    EntityExtractor,
    Entity,
    EntityType,
)

from aurix.intelligence.structured_intent import (
    StructuredIntent,
    IntentSource,
    IntentDisposition,
)


class FakeClock:

    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def context(clock):
    return ContextManager(
        max_entries=3,
        ttl_seconds=120,
        clock=clock,
    )


@pytest.fixture
def extractor():
    return EntityExtractor()


def make_command(
    intent="system.battery",
    command="battery",
    **overrides,
):

    values = {
        "text": command if command is not None else "check battery",
        "intent": intent,
        "command": command,
        "source": IntentSource.DETERMINISTIC,
        "disposition": IntentDisposition.MATCHED,
    }

    values.update(overrides)

    return StructuredIntent(**values)


def make_follow_up(text, extractor):

    return StructuredIntent(
        text=text,
        intent="unknown",
        source=IntentSource.UNKNOWN,
        disposition=IntentDisposition.REJECTED,
        entities=extractor.extract(text),
    )


def record_battery(context):

    return context.record(
        make_command(),
        execution_succeeded=True,
    )


# ==========================================
# Initialization
# ==========================================

def test_initial_context_is_empty(context):

    assert context.size == 0
    assert context.history == ()
    assert context.latest() is None


@pytest.mark.parametrize(
    "capacity",
    [0, -1, 101, 1.5, True, None, "10"],
)
def test_invalid_capacity(capacity):

    with pytest.raises(ValueError):
        ContextManager(max_entries=capacity)


@pytest.mark.parametrize(
    "ttl",
    [
        0,
        -1,
        3601,
        float("nan"),
        float("inf"),
        float("-inf"),
        True,
        None,
        "120",
    ],
)
def test_invalid_ttl(ttl):

    with pytest.raises(ValueError):
        ContextManager(ttl_seconds=ttl)


def test_invalid_clock():

    with pytest.raises(TypeError):
        ContextManager(clock=123)


# ==========================================
# Successful command recording
# ==========================================

@pytest.mark.parametrize(
    "intent,command",
    list(CONTEXT_COMMANDS.items()),
)
def test_supported_commands(
    context, intent, command
):

    result = make_command(intent, command)

    assert context.record(
        result,
        execution_succeeded=True,
    )

    assert context.latest().intent == intent
    assert context.latest().command == command


def test_timestamp_recording(context, clock):

    clock.advance(15)

    assert record_battery(context)

    assert context.latest().timestamp == 15


def test_multiple_commands(context):

    record_battery(context)

    context.record(
        make_command("system.cpu", "cpu"),
        execution_succeeded=True,
    )

    assert context.size == 2
    assert context.latest().command == "cpu"


# ==========================================
# Untrusted context rejection
# ==========================================

@pytest.mark.parametrize(
    "success",
    [False, None, 1, "true"],
)
def test_unsuccessful_execution(
    context, success
):

    record_battery(context)

    assert not context.record(
        make_command(),
        execution_succeeded=success,
    )

    assert context.size == 0


def test_default_execution_not_successful(context):

    assert not context.record(make_command())

    assert context.size == 0


@pytest.mark.parametrize(
    "source",
    [
        IntentSource.ML,
        IntentSource.CONTEXT,
        IntentSource.SPEECH_RECOVERY,
    ],
)
def test_suggestions_not_recorded(
    context, source
):

    record_battery(context)

    result = make_command(
        source=source,
        disposition=IntentDisposition.SUGGESTION,
    )

    assert not context.record(
        result,
        execution_succeeded=True,
    )

    assert context.size == 0


@pytest.mark.parametrize(
    "disposition",
    [
        IntentDisposition.REJECTED,
        IntentDisposition.CLARIFICATION,
    ],
)
def test_unresolved_intent_not_recorded(
    context, disposition
):

    record_battery(context)

    result = make_command(
        disposition=disposition,
        command=None,
    )

    assert not context.record(
        result,
        execution_succeeded=True,
    )

    assert context.size == 0


@pytest.mark.parametrize(
    "intent,command",
    [
        ("utility.time", "time"),
        ("utility.date", "date"),
        ("assistant.help", "help"),
        ("application.open", "chrome"),
        ("file.delete", "delete"),
        ("system.battery", "cpu"),
    ],
)
def test_ineligible_commands(
    context, intent, command
):

    record_battery(context)

    assert not context.record(
        make_command(intent, command),
        execution_succeeded=True,
    )

    assert context.size == 0


@pytest.mark.parametrize(
    "result",
    [None, 123, "battery", {}, []],
)
def test_invalid_record_input(context, result):

    assert not context.record(
        result,
        execution_succeeded=True,
    )


# ==========================================
# Follow-up resolution
# ==========================================

@pytest.mark.parametrize(
    "phrase",
    sorted(FOLLOW_UP_PHRASES),
)
def test_supported_follow_up(
    context, extractor, phrase
):

    record_battery(context)

    result = context.resolve(
        make_follow_up(phrase, extractor)
    )

    assert result.resolved
    assert result.intent == "system.battery"
    assert result.command == "battery"
    assert result.reason == (
        "resolved_recent_command"
    )


@pytest.mark.parametrize(
    "phrase",
    [
        "CHECK IT AGAIN",
        "  check it again  ",
        "Check it again?",
        "Check   it   again",
        "Check it again!",
        "दोबारा चेक करो।",
    ],
)
def test_follow_up_normalization(
    context, extractor, phrase
):

    record_battery(context)

    result = context.resolve(
        make_follow_up(phrase, extractor)
    )

    assert result.resolved
    assert result.command == "battery"


@pytest.mark.parametrize(
    "phrase",
    [
        "Delete it",
        "Close it",
        "Open it",
        "Don't check it again",
        "Do not check again",
        "Never check it again",
        "Check CPU instead",
        "Check battery again",
        "Check it again and delete files",
        "Check it after 5 minutes",
        "Set it to 50%",
        "Check report.pdf",
        "Check Chrome",
        "What is it?",
        "",
    ],
)
def test_unsupported_follow_up(
    context, extractor, phrase
):

    record_battery(context)

    result = context.resolve(
        make_follow_up(phrase, extractor)
    )

    assert not result.resolved
    assert result.command is None


def test_missing_context(context, extractor):

    result = context.resolve(
        make_follow_up(
            "Check it again",
            extractor,
        )
    )

    assert not result.resolved

    assert result.reason == (
        "missing_or_expired_context"
    )


def test_matched_request_not_overridden(context):

    record_battery(context)

    result = context.resolve(
        make_command("system.cpu", "cpu")
    )

    assert not result.resolved
    assert result.reason == "already_matched"


def test_invalid_resolution_input(context):

    result = context.resolve(None)

    assert not result.resolved
    assert result.reason == "invalid_input"


@pytest.mark.parametrize(
    "entity_type,value,reason",
    [
        (
            EntityType.APPLICATION,
            "chrome",
            "explicit_application",
        ),
        (
            EntityType.SYSTEM_RESOURCE,
            "cpu",
            "explicit_resource",
        ),
        (
            EntityType.FILENAME,
            "report.pdf",
            "explicit_filename",
        ),
        (
            EntityType.PERCENTAGE,
            50,
            "explicit_parameter",
        ),
        (
            EntityType.DURATION,
            120,
            "explicit_parameter",
        ),
    ],
)
def test_explicit_entity_guard(
    context, entity_type, value, reason
):

    record_battery(context)

    request = StructuredIntent(
        text="check it again",
        intent="unknown",
        source=IntentSource.UNKNOWN,
        disposition=IntentDisposition.REJECTED,
        entities=(
            Entity(
                type=entity_type,
                value=value,
                text=str(value),
                start=0,
                end=len(str(value)),
            ),
        ),
    )

    result = context.resolve(request)

    assert not result.resolved
    assert result.reason == reason


# ==========================================
# Context expiration
# ==========================================

def test_context_before_expiration(
    context, clock, extractor
):

    record_battery(context)

    clock.advance(119.9)

    result = context.resolve(
        make_follow_up("check again", extractor)
    )

    assert result.resolved


def test_context_at_expiration(
    context, clock, extractor
):

    record_battery(context)

    clock.advance(120)

    result = context.resolve(
        make_follow_up("check again", extractor)
    )

    assert not result.resolved
    assert context.size == 0


def test_context_after_expiration(context, clock):

    record_battery(context)

    clock.advance(121)

    assert context.latest() is None
    assert context.history == ()


def test_partial_expiration(context, clock):

    record_battery(context)

    clock.advance(60)

    context.record(
        make_command("system.cpu", "cpu"),
        execution_succeeded=True,
    )

    clock.advance(61)

    assert context.size == 1
    assert context.latest().command == "cpu"


def test_resolution_does_not_refresh_ttl(
    context, clock, extractor
):

    record_battery(context)

    clock.advance(100)

    assert context.resolve(
        make_follow_up("check again", extractor)
    ).resolved

    clock.advance(20)

    assert not context.resolve(
        make_follow_up("check again", extractor)
    ).resolved


def test_record_purges_expired_entries(
    context, clock
):

    record_battery(context)

    clock.advance(121)

    context.record(
        make_command("system.ram", "ram"),
        execution_succeeded=True,
    )

    assert context.size == 1
    assert context.latest().command == "ram"


# ==========================================
# Bounded history and reset
# ==========================================

def test_bounded_history(context):

    for command in (
        "battery", "cpu", "ram", "disk"
    ):

        context.record(
            make_command(
                f"system.{command}",
                command,
            ),
            execution_succeeded=True,
        )

    assert context.size == 3

    assert tuple(
        entry.command
        for entry in context.history
    ) == ("cpu", "ram", "disk")


def test_capacity_one(clock):

    context = ContextManager(
        max_entries=1,
        clock=clock,
    )

    record_battery(context)

    context.record(
        make_command("system.cpu", "cpu"),
        execution_succeeded=True,
    )

    assert context.size == 1
    assert context.latest().command == "cpu"


def test_clear_context(context):

    record_battery(context)

    context.clear()

    assert context.size == 0
    assert context.latest() is None


def test_independent_context_instances(clock):

    first = ContextManager(clock=clock)
    second = ContextManager(clock=clock)

    record_battery(first)

    assert first.size == 1
    assert second.size == 0


# ==========================================
# Immutability and privacy
# ==========================================

def test_immutable_context_entry(context):

    record_battery(context)

    entry = context.latest()

    assert isinstance(entry, ContextEntry)

    with pytest.raises(FrozenInstanceError):
        entry.command = "cpu"


def test_immutable_resolution(context, extractor):

    record_battery(context)

    result = context.resolve(
        make_follow_up("again", extractor)
    )

    assert isinstance(result, ContextResolution)

    with pytest.raises(FrozenInstanceError):
        result.command = "cpu"


def test_history_is_tuple(context):

    record_battery(context)

    assert isinstance(context.history, tuple)


def test_no_raw_text_retention(context):

    result = make_command(
        text="My private battery request"
    )

    context.record(
        result,
        execution_succeeded=True,
    )

    entry = context.latest()

    assert not hasattr(entry, "text")
    assert not hasattr(entry, "entities")


def test_resolution_does_not_modify_history(
    context, extractor
):

    record_battery(context)

    before = context.history

    context.resolve(
        make_follow_up("check again", extractor)
    )

    assert context.history == before
