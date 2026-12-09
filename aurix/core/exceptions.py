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

class AudioError(AurixError):
    """Base exception for audio operations."""


class AudioDeviceError(AudioError):
    """Raised when an audio device is unavailable."""


class AudioRecordingError(AudioError):
    """Raised when audio recording fails."""

class SpeechRecognitionError(AurixError):
    """Base exception for speech recognition."""


class SpeechModelLoadError(SpeechRecognitionError):
    """Raised when the speech model cannot be loaded."""


class TranscriptionError(SpeechRecognitionError):
    """Raised when audio transcription fails."""

class TTSError(AurixError):
    """Base exception for text-to-speech errors."""


class SpeechSynthesisError(TTSError):
    """Raised when speech generation fails."""


class AudioPlaybackError(TTSError):
    """Raised when generated audio cannot be played."""


class VoiceConfigurationError(TTSError):
    """Raised when voice configuration is invalid."""

class AudioStreamError(AudioError):
    """Raised when continuous audio streaming fails."""


class WakeWordError(AurixError):
    """Base exception for wake word detection."""


class WakeWordModelError(WakeWordError):
    """Raised when a wake word model cannot be loaded."""


class WakeWordDetectionError(WakeWordError):
    """Raised when wake word inference fails."""

class ConversationError(AurixError):
    """Base conversation exception."""


class InvalidStateTransitionError(ConversationError):
    """Raised when an invalid state transition occurs."""