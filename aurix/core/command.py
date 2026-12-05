from dataclasses import dataclass
from enum import Enum
from collections.abc import Callable


class CommandCategory(str, Enum):

    PERSONALITY = "personality"
    SYSTEM = "system"
    UTILITY = "utility"
    ASSISTANT = "assistant"
    AUTOMATION = "automation"


class PermissionLevel(str, Enum):

    READ_ONLY = "read_only"
    STANDARD = "standard"
    SENSITIVE = "sensitive"
    RESTRICTED = "restricted"


@dataclass(frozen=True)
class Command:

    name: str
    handler: Callable[[], str]
    category: CommandCategory
    description: str

    aliases: tuple[str, ...] = ()
    intent: str = ""

    permission: PermissionLevel = PermissionLevel.READ_ONLY

    def __post_init__(self):

        if not isinstance(self.permission, PermissionLevel):
            raise ValueError("Invalid command permission.")

        if (
            self.category == CommandCategory.AUTOMATION
            and self.permission == PermissionLevel.READ_ONLY
        ):
            raise ValueError(
                "Automation commands require an explicit "
                "action permission."
            )