from enum import Enum
from collections.abc import Callable

from aurix.core.command import Command, PermissionLevel
from aurix.core.logger import get_logger


logger = get_logger("security")


class SecurityDecision(str, Enum):

    ALLOW = "allow"
    CONFIRM = "confirm"
    DENY = "deny"


class SecurityManager:

    def __init__(
        self,
        allowed_actions: frozenset[str] = frozenset(),
        confirmation_callback: Callable[[Command], bool] | None = None
    ):

        self._allowed_actions = frozenset(allowed_actions)

        self._confirmation_callback = confirmation_callback

    def evaluate(self, command: Command) -> SecurityDecision:

        permission = command.permission

        if permission == PermissionLevel.RESTRICTED:

            logger.warning(
                "Restricted command denied: %s",
                command.name
            )

            return SecurityDecision.DENY

        if permission == PermissionLevel.READ_ONLY:

            return SecurityDecision.ALLOW

        if command.name not in self._allowed_actions:

            logger.warning(
                "Action not allowlisted: %s",
                command.name
            )

            return SecurityDecision.DENY

        if permission == PermissionLevel.STANDARD:

            return SecurityDecision.ALLOW

        if permission == PermissionLevel.SENSITIVE:

            return SecurityDecision.CONFIRM

        return SecurityDecision.DENY

    def confirm(self, command: Command) -> bool:

        if self.evaluate(command) != SecurityDecision.CONFIRM:
            return False

        if self._confirmation_callback is None:

            logger.warning(
                "No confirmation mechanism available."
            )

            return False

        try:

            approved = (
                self._confirmation_callback(command) is True
            )

        except Exception as error:

            logger.error(
                "Confirmation failed | Error type: %s",
                type(error).__name__
            )

            return False

        logger.info(
            "Confirmation decision: %s | Approved: %s",
            command.name,
            approved
        )

        return approved