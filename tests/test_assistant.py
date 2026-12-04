from aurix.core.assistant import Aurix
from aurix.config import config


def test_identity():
    assistant = Aurix()

    response = assistant.process_command("who are you")

    assert "AURIX" in response


def test_greeting():
    assistant = Aurix()

    response = assistant.process_command("hello")

    assert "Sir" in response
    assert "AURIX" in response


def test_version():
    assistant = Aurix()

    response = assistant.process_command("version")

    assert config.version in response


def test_case_insensitivity():
    assistant = Aurix()

    response = assistant.process_command("HELLO")

    assert "Sir" in response


def test_whitespace():
    assistant = Aurix()

    response = assistant.process_command("  version  ")

    assert config.version in response


def test_unknown_command():
    assistant = Aurix()

    response = assistant.process_command("xyz123")

    assert isinstance(response, str)
    assert len(response) > 0


def test_help():
    assistant = Aurix()

    response = assistant.process_command("help")

    assert "Available commands" in response


def test_cpu_usage():
    assistant = Aurix()

    usage = assistant.monitor.get_cpu_usage()

    assert 0 <= usage <= 100


def test_ram_usage():
    assistant = Aurix()

    usage = assistant.monitor.get_ram_usage()

    assert 0 <= usage <= 100


def test_disk_usage():
    assistant = Aurix()

    disk = assistant.monitor.get_disk_usage()

    assert 0 <= disk["percent"] <= 100

from aurix.core.command import Command, CommandCategory


def test_greeting_alias():

    assistant = Aurix()

    assert "Sir" in assistant.process_command("namaste")


def test_version_alias():

    assistant = Aurix()

    assert config.version in assistant.process_command(
        "aurix version"
    )


def test_dynamic_help():

    assistant = Aurix()

    response = assistant.process_command("help")

    assert "PERSONALITY" in response
    assert "SYSTEM" in response
    assert "UTILITY" in response
    assert "ASSISTANT" in response


def test_empty_command():

    assistant = Aurix()

    assert "please enter" in assistant.process_command("")


def test_whitespace_command():

    assistant = Aurix()

    assert "please enter" in assistant.process_command("   ")


def test_invalid_command_type():

    assistant = Aurix()

    assert "invalid" in assistant.process_command(123)


def test_long_command():

    assistant = Aurix()

    assert "too long" in assistant.process_command("a" * 501)


def test_command_length_boundary():

    assistant = Aurix()

    assistant.registry.register(
        Command(
            name="a" * 500,
            handler=lambda: "Accepted",
            category=CommandCategory.UTILITY,
            description="Boundary test"
        )
    )

    assert assistant.process_command("a" * 500) == "Accepted"


def test_uptime():

    assistant = Aurix()

    response = assistant.process_command("uptime")

    assert "hours" in response
    assert "minutes" in response


def test_assistant_fault_tolerance():

    assistant = Aurix()

    def faulty_handler():
        return 10 / 0

    assistant.registry.register(
        Command(
            name="failure",
            handler=faulty_handler,
            category=CommandCategory.UTILITY,
            description="Test failure"
        )
    )

    response = assistant.process_command("failure")

    assert "Something went wrong" in response

    assert config.version in assistant.process_command(
        "version"
    )