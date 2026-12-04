from dataclasses import dataclass
from enum import Enum
from collections.abc import Callable


class CommandCategory(str, Enum):
    PERSONALITY = "personality"
    SYSTEM = "system"
    UTILITY = "utility"
    ASSISTANT = "assistant"
    AUTOMATION = "automation"


@dataclass(frozen=True)
class Command:

    name: str
    handler: Callable[[], str]
    category: CommandCategory
    description: str
    aliases: tuple[str, ...] = ()
    intent: str = ""