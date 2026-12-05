class AurixError(Exception):
    """Base exception for AURIX."""


class CommandExecutionError(AurixError):
    """Raised when a command handler fails."""


class InvalidCommandError(AurixError):
    """Raised when command input is invalid."""

class ConfigurationError(AurixError):
    """Raised when application configuration is invalid."""
class PermissionDeniedError(AurixError):
    """Raised when a command is not permitted."""


class ConfirmationRequiredError(AurixError):
    """Raised when a command requires user approval."""
    