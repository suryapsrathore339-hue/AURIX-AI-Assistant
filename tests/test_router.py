import pytest

from aurix.core.router import CommandRegistry
from aurix.core.command import Command, CommandCategory
from aurix.core.exceptions import (
    InvalidCommandError,
    CommandExecutionError
)


@pytest.fixture
def registry():

    registry = CommandRegistry()

    registry.register(
        Command(
            name="hello",
            handler=lambda: "Hello, Sir.",
            category=CommandCategory.PERSONALITY,
            description="Greet the user",
            aliases=("hi", "hey", "namaste"),
            intent="greeting"
        )
    )

    return registry


def test_command_execution(registry):
    assert registry.execute("hello") == "Hello, Sir."


def test_alias_execution(registry):
    assert registry.execute("hi") == "Hello, Sir."


def test_case_insensitivity(registry):
    assert registry.execute("HELLO") == "Hello, Sir."


def test_whitespace_normalization(registry):
    assert registry.execute("  hello  ") == "Hello, Sir."


def test_unknown_command(registry):
    assert registry.execute("unknown") is None


def test_command_count(registry):
    assert registry.count() == 1


def test_command_exists(registry):
    assert registry.exists("namaste")
    assert not registry.exists("unknown")


def test_list_commands(registry):
    assert registry.list_commands() == ["hello"]


def test_category_filter(registry):

    commands = registry.get_by_category(
        CommandCategory.PERSONALITY
    )

    assert len(commands) == 1
    assert commands[0].name == "hello"


def test_command_metadata(registry):

    command = registry.get("hi")

    assert command.intent == "greeting"
    assert command.name == "hello"


def test_duplicate_registration(registry):

    with pytest.raises(ValueError):

        registry.register(
            Command(
                name="HELLO",
                handler=lambda: "Duplicate",
                category=CommandCategory.UTILITY,
                description="Duplicate command"
            )
        )


def test_alias_collision(registry):

    with pytest.raises(ValueError):

        registry.register(
            Command(
                name="welcome",
                handler=lambda: "Welcome",
                category=CommandCategory.PERSONALITY,
                description="Welcome command",
                aliases=("hi",)
            )
        )

    assert not registry.exists("welcome")
    assert registry.count() == 1


def test_unregister(registry):

    assert registry.unregister("hello")
    assert not registry.exists("hello")
    assert not registry.exists("hi")
    assert registry.count() == 0


def test_unregister_using_alias(registry):

    assert registry.unregister("namaste")
    assert not registry.exists("hello")


def test_invalid_input(registry):

    with pytest.raises(InvalidCommandError):
        registry.execute(123)


def test_handler_exception(registry):

    def faulty_handler():
        return 10 / 0

    registry.register(
        Command(
            name="failure",
            handler=faulty_handler,
            category=CommandCategory.UTILITY,
            description="Test failure"
        )
    )

    with pytest.raises(CommandExecutionError) as error:
        registry.execute("failure")

    assert isinstance(
        error.value.__cause__,
        ZeroDivisionError
    )


def test_invalid_return_type(registry):

    registry.register(
        Command(
            name="invalid",
            handler=lambda: 123,
            category=CommandCategory.UTILITY,
            description="Invalid response"
        )
    )

    with pytest.raises(CommandExecutionError):
        registry.execute("invalid")