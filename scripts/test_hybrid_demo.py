
from unittest.mock import Mock
from types import SimpleNamespace

from aurix.core.assistant import Aurix

from aurix.intelligence.hybrid import (
    HybridIntelligenceRouter,
)

from aurix.intelligence.structured_intent import (
    IntentSource,
    IntentDisposition,
)


def main():

    assistant = Aurix()

    predictor = Mock(
        return_value=SimpleNamespace(
            intent="system.ram",
            accepted=True,
            scope_probability=0.98,
            decision_score=1.5,
            margin=2.0,
        )
    )

    router = HybridIntelligenceRouter(
        registry=assistant.registry,
        predictor=predictor,
        speech_recoverer=lambda text: (
            "battery"
            if text == "bat tree"
            else None
        ),
    )

    def display(text, **options):

        result = router.route(text, **options)

        print(f"\nRequest: {text}")
        print(f"Intent: {result.intent}")
        print(f"Source: {result.source.value}")
        print(f"Disposition: {result.disposition.value}")
        print(f"Command: {result.command}")
        print(f"Reason: {result.reason}")

        return result

    print("===== DETERMINISTIC ROUTING =====")

    result = display(
        "battery",
        ml_enabled=True,
    )

    assert result.is_matched
    assert result.source is IntentSource.DETERMINISTIC

    predictor.assert_not_called()

    print("\n===== MISSING CONTEXT =====")

    result = display(
        "check it again",
        context_enabled=True,
        ml_enabled=True,
    )

    assert result.requires_clarification

    predictor.assert_not_called()

    print("\n===== CONTEXT RECORDING =====")

    result = router.route("battery")

    # Simulated successful execution.
    assert router.record_execution(
        result,
        succeeded=True,
    )

    result = display(
        "check it again",
        context_enabled=True,
        ml_enabled=True,
    )

    assert result.is_suggestion
    assert result.source is IntentSource.CONTEXT
    assert result.command == "battery"

    predictor.assert_not_called()

    print("\n===== SPEECH RECOVERY =====")

    result = display(
        "bat tree",
        spoken=True,
        speech_recovery_enabled=True,
        ml_enabled=True,
    )

    assert result.source is (
        IntentSource.SPEECH_RECOVERY
    )

    assert result.is_suggestion

    predictor.assert_not_called()

    print("\n===== ML ROUTING =====")

    result = display(
        "how much RAM is available",
        ml_enabled=True,
    )

    assert result.source is IntentSource.ML
    assert result.command == "ram"
    assert result.is_suggestion

    predictor.assert_called_once()

    print("\n===== SAFETY GUARD =====")

    predictor.reset_mock()

    for text in (
        "delete it",
        "don't check battery",
        "buy RAM",
        "explain CPU",
    ):

        result = display(
            text,
            spoken=True,
            speech_recovery_enabled=True,
            context_enabled=True,
            ml_enabled=True,
        )

        assert result.is_rejected
        assert result.command is None

    predictor.assert_not_called()

    print("\n===== DISABLED FEATURES =====")

    result = display(
        "how much RAM is available",
    )

    assert result.is_rejected

    predictor.assert_not_called()

    print("\n===== CONTEXT RESET =====")

    router.clear_context()

    assert router.context.size == 0

    print("\nALL HYBRID ROUTING ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
