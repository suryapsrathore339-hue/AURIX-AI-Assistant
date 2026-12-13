
from aurix.intelligence.context import ContextManager

from aurix.intelligence.entities import EntityExtractor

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


extractor = EntityExtractor()

clock = FakeClock()

context = ContextManager(
    max_entries=3,
    ttl_seconds=120,
    clock=clock,
)


def make_command(intent, command):

    return StructuredIntent(
        text=command,
        intent=intent,
        source=IntentSource.DETERMINISTIC,
        disposition=IntentDisposition.MATCHED,
        command=command,
        entities=extractor.extract(command),
    )


def make_follow_up(text):

    return StructuredIntent(
        text=text,
        intent="unknown",
        source=IntentSource.UNKNOWN,
        disposition=IntentDisposition.REJECTED,
        entities=extractor.extract(text),
    )


def display(text):

    result = context.resolve(
        make_follow_up(text)
    )

    print(f"\nRequest: {text}")
    print(f"Resolved: {result.resolved}")
    print(f"Intent: {result.intent}")
    print(f"Command: {result.command}")
    print(f"Reason: {result.reason}")

    return result


def main():

    print("===== MISSING CONTEXT =====")

    assert not display(
        "Check it again"
    ).resolved

    print("\n===== BATTERY CONTEXT =====")

    assert context.record(
        make_command(
            "system.battery",
            "battery",
        ),
        execution_succeeded=True,
    )

    assert display(
        "Check it again"
    ).command == "battery"

    assert display(
        "Dobara check karo"
    ).command == "battery"

    assert display(
        "इसे दोबारा चेक करो"
    ).command == "battery"

    print("\n===== UNSUPPORTED REFERENCES =====")

    assert not display(
        "Delete it"
    ).resolved

    assert not display(
        "Don't check it again"
    ).resolved

    assert not display(
        "Check CPU instead"
    ).resolved

    print("\n===== UPDATED CONTEXT =====")

    assert context.record(
        make_command("system.cpu", "cpu"),
        execution_succeeded=True,
    )

    assert display(
        "Check again"
    ).command == "cpu"

    print("\n===== CONTEXT EXPIRATION =====")

    clock.advance(121)

    assert not display(
        "Check it again"
    ).resolved

    assert context.size == 0

    print("\n===== BOUNDED HISTORY =====")

    for resource in (
        "battery", "cpu", "ram", "disk"
    ):

        assert context.record(
            make_command(
                f"system.{resource}",
                resource,
            ),
            execution_succeeded=True,
        )

    commands = [
        entry.command
        for entry in context.history
    ]

    print("Stored commands:", commands)

    assert commands == ["cpu", "ram", "disk"]

    print("\n===== CONTEXT RESET =====")

    context.clear()

    assert context.size == 0

    print("Context cleared successfully.")

    print("\nALL CONTEXT ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
