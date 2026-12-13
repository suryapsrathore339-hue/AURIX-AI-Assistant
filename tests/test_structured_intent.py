
import json
import pytest

from dataclasses import FrozenInstanceError

from aurix.intelligence.entities import (
    EntityExtractor,
    EntityType,
)

from aurix.intelligence.structured_intent import (
    StructuredIntent,
    IntentSource,
    IntentDisposition,
)


@pytest.fixture
def extractor():
    return EntityExtractor()


def make_intent(**overrides):

    values = {
        "text": "battery",
        "intent": "system.battery",
        "source": IntentSource.DETERMINISTIC,
        "disposition": IntentDisposition.MATCHED,
        "command": "battery",
    }

    values.update(overrides)

    return StructuredIntent(**values)


# ==========================================
# Valid intent states
# ==========================================

def test_deterministic_match():

    result = make_intent()

    assert result.is_matched
    assert not result.is_suggestion
    assert not result.is_rejected
    assert not result.requires_clarification


@pytest.mark.parametrize(
    "source",
    [
        IntentSource.ML,
        IntentSource.SPEECH_RECOVERY,
        IntentSource.CONTEXT,
    ],
)
def test_inferred_suggestion(source):

    result = make_intent(
        source=source,
        disposition=IntentDisposition.SUGGESTION,
    )

    assert result.is_suggestion
    assert not result.is_matched


def test_clarification():

    result = make_intent(
        intent="unknown",
        source=IntentSource.CONTEXT,
        disposition=IntentDisposition.CLARIFICATION,
        command=None,
        reason="missing_context",
    )

    assert result.requires_clarification
    assert result.command is None


def test_rejected_intent():

    result = make_intent(
        intent="unknown",
        source=IntentSource.UNKNOWN,
        disposition=IntentDisposition.REJECTED,
        command=None,
    )

    assert result.is_rejected
    assert result.command is None


# ==========================================
# State consistency
# ==========================================

@pytest.mark.parametrize(
    "source",
    [
        IntentSource.ML,
        IntentSource.SPEECH_RECOVERY,
        IntentSource.CONTEXT,
        IntentSource.UNKNOWN,
    ],
)
def test_non_deterministic_match_rejected(source):

    with pytest.raises(ValueError):
        make_intent(source=source)


@pytest.mark.parametrize(
    "disposition",
    [
        IntentDisposition.MATCHED,
        IntentDisposition.SUGGESTION,
    ],
)
def test_command_required(disposition):

    with pytest.raises(ValueError):
        make_intent(
            disposition=disposition,
            command=None,
        )


@pytest.mark.parametrize(
    "disposition",
    [
        IntentDisposition.REJECTED,
        IntentDisposition.CLARIFICATION,
    ],
)
def test_unresolved_command_rejected(disposition):

    with pytest.raises(ValueError):
        make_intent(disposition=disposition)


@pytest.mark.parametrize(
    "disposition",
    [
        IntentDisposition.MATCHED,
        IntentDisposition.SUGGESTION,
    ],
)
def test_unknown_intent_cannot_match(disposition):

    with pytest.raises(ValueError):
        make_intent(
            intent="unknown",
            disposition=disposition,
        )


def test_unknown_source_cannot_suggest():

    with pytest.raises(ValueError):
        make_intent(
            source=IntentSource.UNKNOWN,
            disposition=IntentDisposition.SUGGESTION,
        )


# ==========================================
# Input validation
# ==========================================

@pytest.mark.parametrize(
    "text",
    [None, 123, [], {}],
)
def test_invalid_text(text):

    with pytest.raises(TypeError):
        make_intent(text=text)


def test_input_length_limit():

    with pytest.raises(ValueError):
        make_intent(text="a" * 501)


@pytest.mark.parametrize(
    "intent",
    ["", "   ", None, 123],
)
def test_invalid_intent(intent):

    with pytest.raises(ValueError):
        make_intent(intent=intent)


@pytest.mark.parametrize(
    "command",
    ["", "   ", 123],
)
def test_invalid_command(command):

    with pytest.raises(ValueError):
        make_intent(command=command)


def test_invalid_source():

    with pytest.raises(TypeError):
        make_intent(source="ml")


def test_invalid_disposition():

    with pytest.raises(TypeError):
        make_intent(disposition="matched")


def test_invalid_entity_container():

    with pytest.raises(TypeError):
        make_intent(entities=[])


def test_invalid_entity_object():

    with pytest.raises(TypeError):
        make_intent(entities=("battery",))


def test_invalid_reason():

    with pytest.raises(TypeError):
        make_intent(reason=None)


@pytest.mark.parametrize(
    "flag",
    [1, "true", None],
)
def test_invalid_context_flag(flag):

    with pytest.raises(TypeError):
        make_intent(context_used=flag)


# ==========================================
# Prediction metric validation
# ==========================================

@pytest.mark.parametrize(
    "probability",
    [0.0, 0.5, 0.98, 1.0],
)
def test_valid_scope_probability(probability):

    result = make_intent(
        scope_probability=probability,
    )

    assert result.scope_probability == probability


@pytest.mark.parametrize(
    "probability",
    [
        -0.1,
        1.1,
        float("nan"),
        float("inf"),
        float("-inf"),
        True,
        "0.9",
    ],
)
def test_invalid_scope_probability(probability):

    with pytest.raises(ValueError):
        make_intent(
            scope_probability=probability,
        )


@pytest.mark.parametrize(
    "score",
    [-2.0, -0.5, 0.0, 1.5, 5.0],
)
def test_valid_decision_score(score):

    result = make_intent(decision_score=score)

    assert result.decision_score == score


@pytest.mark.parametrize(
    "score",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
        True,
        "1.5",
    ],
)
def test_invalid_decision_score(score):

    with pytest.raises(ValueError):
        make_intent(decision_score=score)


@pytest.mark.parametrize(
    "margin",
    [0.0, 0.4, 2.5],
)
def test_valid_margin(margin):

    result = make_intent(margin=margin)

    assert result.margin == margin


@pytest.mark.parametrize(
    "margin",
    [
        -0.1,
        float("nan"),
        float("inf"),
        float("-inf"),
        False,
        "0.4",
    ],
)
def test_invalid_margin(margin):

    with pytest.raises(ValueError):
        make_intent(margin=margin)


# ==========================================
# Entity access
# ==========================================

def test_get_entities(extractor):

    result = make_intent(
        entities=extractor.extract(
            "Check battery and CPU"
        ),
    )

    resources = result.get_entities(
        EntityType.SYSTEM_RESOURCE
    )

    assert len(resources) == 2


def test_get_entity_values(extractor):

    result = make_intent(
        entities=extractor.extract(
            "Check battery and CPU"
        ),
    )

    assert result.get_entity_values(
        EntityType.SYSTEM_RESOURCE
    ) == ("battery", "cpu")


def test_has_entity(extractor):

    result = make_intent(
        entities=extractor.extract("battery"),
    )

    assert result.has_entity(
        EntityType.SYSTEM_RESOURCE
    )

    assert not result.has_entity(
        EntityType.APPLICATION
    )


def test_missing_entity():

    result = make_intent()

    assert result.get_entities(
        EntityType.APPLICATION
    ) == ()

    assert result.get_entity_values(
        EntityType.APPLICATION
    ) == ()


# ==========================================
# Immutability and serialization
# ==========================================

def test_immutable_intent():

    result = make_intent()

    with pytest.raises(FrozenInstanceError):
        result.command = "cpu"


def test_serialization(extractor):

    result = make_intent(
        entities=extractor.extract("battery"),
    )

    data = result.to_dict()

    assert data["intent"] == "system.battery"
    assert data["source"] == "deterministic"
    assert data["disposition"] == "matched"
    assert data["command"] == "battery"

    assert data["entities"][0]["type"] == (
        "system_resource"
    )

    assert data["entities"][0]["value"] == "battery"


def test_json_compatibility(extractor):

    result = make_intent(
        text="बैटरी",
        entities=extractor.extract("बैटरी"),
    )

    serialized = json.dumps(
        result.to_dict(),
        ensure_ascii=False,
        allow_nan=False,
    )

    restored = json.loads(serialized)

    assert restored == result.to_dict()


def test_serialization_is_independent(extractor):

    result = make_intent(
        entities=extractor.extract("battery"),
    )

    data = result.to_dict()

    data["command"] = "cpu"
    data["entities"][0]["value"] = "cpu"

    assert result.command == "battery"

    assert result.entities[0].value == "battery"


def test_context_used_flag():

    result = make_intent(
        source=IntentSource.CONTEXT,
        disposition=IntentDisposition.SUGGESTION,
        context_used=True,
    )

    assert result.context_used is True

    assert result.to_dict()["context_used"] is True
