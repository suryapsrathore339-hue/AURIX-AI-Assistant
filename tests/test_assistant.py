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