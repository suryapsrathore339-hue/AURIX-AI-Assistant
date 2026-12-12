
"""Safe mapping from predicted intents to registered commands."""

from types import MappingProxyType

from aurix.core.command import PermissionLevel


INTENT_COMMAND_MAP = MappingProxyType({
    "system.battery": "battery",
    "system.cpu": "cpu",
    "system.ram": "ram",
    "system.disk": "disk",
    "system.info": "system status",
    "system.uptime": "uptime",
    "utility.time": "time",
    "utility.date": "date",
    "personality.greeting": "hello",
    "personality.identity": "who are you",
    "assistant.help": "help",
    "assistant.version": "version",
})


def suggest_command(prediction, registry):

    """Return a registered read-only command or None."""

    if not prediction.accepted:
        return None

    command_name = INTENT_COMMAND_MAP.get(
        prediction.intent
    )

    if command_name is None:
        return None

    command = registry.get(command_name)

    if command is None:
        return None

    if command.permission != PermissionLevel.READ_ONLY:
        return None

    return command_name
