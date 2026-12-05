import pytest

from unittest.mock import Mock

from aurix.core.command import (
    Command,
    CommandCategory,
    PermissionLevel
)

from aurix.core.security import (
    SecurityManager,
    SecurityDecision
)

from aurix.core.router import CommandRegistry

from aurix.core.exceptions import (
    PermissionDeniedError,
    ConfirmationRequiredError
)


def make_command(
    name="test action",
    permission=PermissionLevel.STANDARD,
    handler=None,
    aliases=()
):

    if handler is None:

        handler = Mock(return_value="Executed")

    category = (
        CommandCategory.UTILITY
        if permission == PermissionLevel.READ_ONLY
        else CommandCategory.AUTOMATION
    )

    return Command(
        name=name,
        handler=handler,
        category=category,
        description="Security test command",
        permission=permission,
        aliases=aliases
    )


def test_read_only_allowed():

    security = SecurityManager()

    command = make_command(
        permission=PermissionLevel.READ_ONLY
    )

    assert (
        security.evaluate(command)
        == SecurityDecision.ALLOW
    )


def test_standard_allowlisted():

    security = SecurityManager(
        allowed_actions={"test action"}
    )

    command = make_command()

    assert (
        security.evaluate(command)
        == SecurityDecision.ALLOW
    )


def test_standard_not_allowlisted():

    security = SecurityManager()

    command = make_command()

    assert (
        security.evaluate(command)
        == SecurityDecision.DENY
    )


def test_sensitive_requires_confirmation():

    security = SecurityManager(
        allowed_actions={"test action"}
    )

    command = make_command(
        permission=PermissionLevel.SENSITIVE
    )

    assert (
        security.evaluate(command)
        == SecurityDecision.CONFIRM
    )


def test_sensitive_not_allowlisted():

    security = SecurityManager()

    command = make_command(
        permission=PermissionLevel.SENSITIVE
    )

    assert (
        security.evaluate(command)
        == SecurityDecision.DENY
    )


def test_restricted_always_denied():

    security = SecurityManager(
        allowed_actions={"test action"},
        confirmation_callback=lambda command: True
    )

    command = make_command(
        permission=PermissionLevel.RESTRICTED
    )

    assert (
        security.evaluate(command)
        == SecurityDecision.DENY
    )

    assert security.confirm(command) is False


def test_confirmation_approved():

    security = SecurityManager(
        allowed_actions={"test action"},
        confirmation_callback=lambda command: True
    )

    command = make_command(
        permission=PermissionLevel.SENSITIVE
    )

    assert security.confirm(command) is True


def test_confirmation_denied():

    security = SecurityManager(
        allowed_actions={"test action"},
        confirmation_callback=lambda command: False
    )

    command = make_command(
        permission=PermissionLevel.SENSITIVE
    )

    assert security.confirm(command) is False


def test_missing_confirmation_callback():

    security = SecurityManager(
        allowed_actions={"test action"}
    )

    command = make_command(
        permission=PermissionLevel.SENSITIVE
    )

    assert security.confirm(command) is False


def test_invalid_confirmation_response():

    security = SecurityManager(
        allowed_actions={"test action"},
        confirmation_callback=lambda command: "yes"
    )

    command = make_command(
        permission=PermissionLevel.SENSITIVE
    )

    assert security.confirm(command) is False


def test_confirmation_exception():

    def faulty_callback(command):

        raise RuntimeError("Confirmation failed")

    security = SecurityManager(
        allowed_actions={"test action"},
        confirmation_callback=faulty_callback
    )

    command = make_command(
        permission=PermissionLevel.SENSITIVE
    )

    assert security.confirm(command) is False


def test_restricted_handler_never_called():

    handler = Mock(return_value="Executed")

    registry = CommandRegistry()

    registry.register(
        make_command(
            permission=PermissionLevel.RESTRICTED,
            handler=handler
        )
    )

    with pytest.raises(PermissionDeniedError):

        registry.execute("test action")

    handler.assert_not_called()


def test_unapproved_handler_never_called():

    handler = Mock(return_value="Executed")

    security = SecurityManager(
        allowed_actions={"test action"},
        confirmation_callback=lambda command: False
    )

    registry = CommandRegistry(security=security)

    registry.register(
        make_command(
            permission=PermissionLevel.SENSITIVE,
            handler=handler
        )
    )

    with pytest.raises(ConfirmationRequiredError):

        registry.execute("test action")

    handler.assert_not_called()


def test_alias_cannot_bypass_security():

    handler = Mock(return_value="Executed")

    registry = CommandRegistry()

    registry.register(
        make_command(
            permission=PermissionLevel.RESTRICTED,
            handler=handler,
            aliases=("alternative action",)
        )
    )

    with pytest.raises(PermissionDeniedError):

        registry.execute("alternative action")

    handler.assert_not_called()


def test_approved_handler_executes_once():

    handler = Mock(return_value="Executed")

    security = SecurityManager(
        allowed_actions={"test action"},
        confirmation_callback=lambda command: True
    )

    registry = CommandRegistry(security=security)

    registry.register(
        make_command(
            permission=PermissionLevel.SENSITIVE,
            handler=handler
        )
    )

    assert registry.execute("test action") == "Executed"

    handler.assert_called_once()