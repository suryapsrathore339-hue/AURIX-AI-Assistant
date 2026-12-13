
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock, patch

import aurix.core.assistant as assistant_module

from aurix.core.assistant import Aurix


def main():

    classifier = Mock()

    classifier.predict.return_value = (
        SimpleNamespace(
            intent="system.ram",
            accepted=True,
            scope_probability=0.98,
            decision_score=1.5,
            margin=2.0,
        )
    )

    enabled_config = replace(
        assistant_module.config,
        conversation_context_enabled=True,
        ml_intent_enabled=True,
        speech_recovery_enabled=False,
    )

    with patch.object(
        assistant_module,
        "config",
        enabled_config,
    ):

        assistant = Aurix(
            intent_classifier=classifier
        )

        def display(command):

            answer = assistant.process_command(
                command
            )

            print(f"\nYou: {command}")
            print(f"AURIX: {answer}")

            return answer

        print("===== MISSING CONTEXT =====")

        answer = display("check it again")

        assert "not sure" in answer.lower()

        classifier.predict.assert_not_called()

        print("\n===== DETERMINISTIC EXECUTION =====")

        display("battery")

        assert assistant.intelligence.context.size == 1

        classifier.predict.assert_not_called()

        print("\n===== CONTEXTUAL SUGGESTION =====")

        answer = display("check it again")

        assert "'battery'" in answer

        assert assistant.intelligence.context.size == 1

        classifier.predict.assert_not_called()

        print("\n===== CONTEXT UPDATE =====")

        display("cpu")

        answer = display("check it again")

        assert "'cpu'" in answer

        print("\n===== UNSAFE REQUEST =====")

        display("delete it")

        assert assistant.intelligence.context.size == 0

        classifier.predict.assert_not_called()

        print("\n===== ML SUGGESTION =====")

        answer = display(
            "how much RAM is available"
        )

        assert "'ram'" in answer

        classifier.predict.assert_called_once()

        assert assistant.intelligence.context.size == 0

        print("\n===== EXPLICIT EXECUTION =====")

        display("ram")

        assert assistant.intelligence.context.size == 1

        print("\n===== SESSION RESET =====")

        assistant.clear_context()

        answer = display("check it again")

        assert "not sure" in answer.lower()

        assert assistant.intelligence.context.size == 0

        print(
            "\nALL ASSISTANT INTEGRATION "
            "ASSERTIONS PASSED"
        )


if __name__ == "__main__":
    main()
