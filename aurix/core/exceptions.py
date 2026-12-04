class AurixError(Exception):
    """Base exception for AURIX."""


class CommandExecutionError(AurixError):
    """Raised when a command handler fails."""


class InvalidCommandError(AurixError):
    """Raised when command input is invalid."""