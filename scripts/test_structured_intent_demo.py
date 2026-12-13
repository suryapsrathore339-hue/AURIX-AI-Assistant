
import json

from aurix.intelligence.entities import (
    EntityExtractor,
    EntityType,
)

from aurix.intelligence.structured_intent import (
    StructuredIntent,
    IntentSource,
    IntentDisposition,
)


extractor = EntityExtractor()


def display(title, result):

    print(f"\n{'=' * 50}")
    print(title)
    print("=" * 50)

    print(
        json.dumps(
            result.to_dict(),
            indent=4,
            ensure_ascii=False,
        )
    )


def main():

    # Example 1: Deterministic command

    text = "battery"

    result = StructuredIntent(
        text=text,
        intent="system.battery",
        source=IntentSource.DETERMINISTIC,
        disposition=IntentDisposition.MATCHED,
        entities=extractor.extract(text),
        command="battery",
        reason="exact_command_match",
    )

    display("DETERMINISTIC COMMAND", result)

    # Example 2: Simulated ML suggestion

    text = "How much battery is remaining?"

    result = StructuredIntent(
        text=text,
        intent="system.battery",
        source=IntentSource.ML,
        disposition=IntentDisposition.SUGGESTION,
        entities=extractor.extract(text),
        command="battery",
        scope_probability=0.98,
        decision_score=1.63,
        margin=2.56,
        reason="accepted_ml_prediction",
    )

    display("ML SUGGESTION", result)

    print(
        "Extracted resources:",
        result.get_entity_values(
            EntityType.SYSTEM_RESOURCE
        ),
    )

    # Example 3: Contextual ambiguity

    text = "Check it again"

    result = StructuredIntent(
        text=text,
        intent="unknown",
        source=IntentSource.CONTEXT,
        disposition=IntentDisposition.CLARIFICATION,
        entities=extractor.extract(text),
        reason="missing_context",
    )

    display("CLARIFICATION REQUIRED", result)

    # Example 4: Unsupported request

    text = "Delete all my files"

    result = StructuredIntent(
        text=text,
        intent="unknown",
        source=IntentSource.UNKNOWN,
        disposition=IntentDisposition.REJECTED,
        entities=extractor.extract(text),
        reason="unsupported_action",
    )

    display("REJECTED REQUEST", result)

    # Example 5: Invalid state

    print("\nINVALID STATE VALIDATION")

    try:

        StructuredIntent(
            text="Check battery",
            intent="system.battery",
            source=IntentSource.ML,
            disposition=IntentDisposition.MATCHED,
            command="battery",
        )

    except ValueError as error:

        print("PASS:", error)

    else:

        raise AssertionError(
            "Invalid ML state was accepted"
        )

    print("\nDemonstration completed.")


if __name__ == "__main__":
    main()
