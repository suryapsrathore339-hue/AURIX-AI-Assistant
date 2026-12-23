import os

from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

from aurix.core.exceptions import ConfigurationError


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env", override=False)


def parse_bool(value: str) -> bool:

    value = value.strip().lower()

    if value in {"true", "1", "yes", "on"}:
        return True

    if value in {"false", "0", "no", "off"}:
        return False

    raise ConfigurationError("Invalid Boolean configuration.")


@dataclass(frozen=True)
class Config:

    assistant_name: str = "AURIX"
    user_title: str = "Sir"
    version: str = "0.19.0"

    environment: str = "development"
    debug: bool = False

    voice_gender: str = "female"
    personality: str = "witty"
    architecture: str = "hybrid"

    default_language: str = "en-IN"
    wake_word: str = "Hey Aurix"

    log_level: str = "INFO"
    log_dir: Path = BASE_DIR / "logs"

    api_key: str = field(
        default="",
        repr=False
    )
    audio_sample_rate: int = 16000
    audio_channels: int = 1
    audio_duration: float = 8.0

    speech_model: str = "base"
    speech_device: str = "cpu"
    speech_threads: int = 4
    speech_sample_rate: int = 16000
    speech_context_enabled: bool = False
    speech_recovery_enabled: bool = False
    ml_intent_enabled: bool = False
    conversation_context_enabled: bool = False

    filesystem_roots_json: str = "{}"

    # Text-to-speech configuration

    tts_enabled: bool = True

    tts_online_enabled: bool = False

    tts_english_voice: str = "en-IN-NeerjaNeural"

    tts_hindi_voice: str = "hi-IN-SwaraNeural"

    tts_rate: int = -5

    tts_pitch: int = -5

    tts_volume: int = 0

    tts_timeout: float = 20.0

    tts_max_text_length: int = 2000

    tts_offline_rate: int = 175

    tts_offline_volume: float = 1.0

    tts_offline_voice: str = ""

    tts_prefer_female: bool = True

    tts_fallback_enabled: bool = True

    wake_sample_rate: int = 16000
    wake_chunk_ms: int = 80
    wake_queue_size: int = 32

    wake_threshold: float = 0.97
    wake_confirmation_frames: int = 2
    wake_cooldown: float = 2.0

    wake_model: str = str(BASE_DIR / "models" / "wakeword" / "hey_aurix.onnx")

    wake_enabled: bool = False

    conversation_timeout: float = 30.0
    conversation_max_turns: int = 5
    conversation_followup: bool = True
    wake_activation_timeout: float = 300.0
    memory_enabled: bool = False
    personalization_enabled: bool = False
    personal_context_enabled: bool = False
    generative_enabled: bool = False
    generative_context_enabled: bool = False
    executive_enabled: bool = False
    executive_model_planning_enabled: bool = False

    def __post_init__(self):

        if not self.assistant_name.strip():
            raise ConfigurationError(
                "Assistant name cannot be empty."
            )

        if not self.user_title.strip():
            raise ConfigurationError(
                "User title cannot be empty."
            )

        if self.environment not in {
            "development",
            "testing",
            "production"
        }:
            raise ConfigurationError(
                "Invalid application environment."
            )

        if self.log_level not in {
            "DEBUG",
            "INFO",
            "WARNING",
            "ERROR",
            "CRITICAL"
        }:
            raise ConfigurationError(
                "Invalid logging level."
            )

        if self.voice_gender not in {
            "male",
            "female"
        }:
            raise ConfigurationError(
                "Invalid voice gender."
            )

        if not isinstance(self.debug, bool):
            raise ConfigurationError(
                "Debug must be a Boolean."
            )

        if type(self.personalization_enabled) is not bool or type(self.personal_context_enabled) is not bool:
            raise ConfigurationError("Personalization opt-in flags must be Boolean.")

        if type(self.generative_enabled) is not bool or type(self.generative_context_enabled) is not bool:
            raise ConfigurationError("Generative opt-in flag must be a Boolean.")

        if type(self.executive_enabled) is not bool or type(self.executive_model_planning_enabled) is not bool:
            raise ConfigurationError("Executive opt-in flags must be Boolean.")

        if type(self.memory_enabled) is not bool:
            raise ConfigurationError("Memory opt-in flag must be a Boolean.")

        if not isinstance(self.conversation_context_enabled, bool):
            raise ConfigurationError("Conversation context flag must be a Boolean.")

        if not isinstance(self.ml_intent_enabled, bool):
            raise ConfigurationError(
                "ML intent flag must be a Boolean."
            )

        if self.environment == "production" and self.debug:
            raise ConfigurationError(
                "Debug mode is not allowed in production."
            )

        if self.audio_sample_rate <= 0:
            raise ConfigurationError(
                "Audio sample rate must be positive."
            )

        if self.audio_channels != 1:
            raise ConfigurationError(
                "Only mono audio is currently supported."
            )

        if not 0 < self.audio_duration <= 60:
            raise ConfigurationError(
                "Audio duration must be between 0 and 60 seconds."
            )

        if self.speech_model not in {
            "tiny",
            "base",
            "small",
            "medium",
            "large",
            "turbo"
        }:
            raise ConfigurationError(
                "Invalid speech recognition model."
            )

        if self.speech_device not in {"cpu", "cuda"}:
            raise ConfigurationError(
                "Invalid speech recognition device."
            )

        if self.speech_threads <= 0:
            raise ConfigurationError(
                "Speech threads must be positive."
            )

        if self.speech_sample_rate != 16000:
            raise ConfigurationError(
                "Whisper requires 16000 Hz audio."
            )

        if not -50 <= self.tts_rate <= 50:
            raise ConfigurationError("Invalid TTS rate.")

        if not -50 <= self.tts_pitch <= 50:
            raise ConfigurationError("Invalid TTS pitch.")

        if not -100 <= self.tts_volume <= 50:
            raise ConfigurationError("Invalid TTS volume.")

        if not 0 < self.tts_timeout <= 120:
            raise ConfigurationError("Invalid TTS timeout.")

        if not 0 < self.tts_max_text_length <= 10000:
            raise ConfigurationError("Invalid TTS text limit.")

        if not 50 <= self.tts_offline_rate <= 400:
            raise ConfigurationError("Invalid offline speech rate.")

        if not 0 <= self.tts_offline_volume <= 1:
            raise ConfigurationError("Invalid offline volume.")

        if self.wake_sample_rate != 16000:
            raise ConfigurationError(
                "Wake word detection requires 16 kHz audio."
            )

        if self.wake_chunk_ms != 80:
            raise ConfigurationError(
                "Wake word chunks must be 80 milliseconds."
            )

        if not 1 <= self.wake_queue_size <= 256:
            raise ConfigurationError(
                "Invalid wake word queue capacity."
            )

        if not 0.0 < self.wake_threshold <= 1.0:
            raise ConfigurationError(
                "Wake word threshold must be between 0 and 1."
            )

        if type(self.wake_confirmation_frames) is not int or not 1 <= self.wake_confirmation_frames <= 10:
            raise ConfigurationError("Invalid wake confirmation frames.")

        if not 0.0 <= self.wake_cooldown <= 60.0:
            raise ConfigurationError(
                "Invalid wake word cooldown."
            )

        if not self.wake_model.strip():
            raise ConfigurationError(
                "Wake word model cannot be empty."
            )

        if not 5.0 <= self.conversation_timeout <= 300.0:
            raise ConfigurationError(
                "Invalid conversation timeout."
            )

        if not 1 <= self.conversation_max_turns <= 20:
            raise ConfigurationError(
                "Invalid maximum conversation turns."
            )

        if not 10.0 <= self.wake_activation_timeout <= 3600.0:
            raise ConfigurationError(
                "Invalid wake monitoring timeout."
            )
    @property
    def has_api_key(self) -> bool:

        return bool(self.api_key.strip())

    @classmethod
    def from_env(cls):

        log_path = Path(
            os.getenv("AURIX_LOG_DIR", "logs")
        )

        if not log_path.is_absolute():
            log_path = BASE_DIR / log_path

        return cls(
            filesystem_roots_json=os.getenv("AURIX_FILESYSTEM_ROOTS", "{}"),
            memory_enabled=parse_bool(os.getenv("AURIX_MEMORY_ENABLED", "false")),
            personalization_enabled=parse_bool(os.getenv("AURIX_PERSONALIZATION_ENABLED", "false")),
            personal_context_enabled=parse_bool(os.getenv("AURIX_PERSONAL_CONTEXT_ENABLED", "false")),
            generative_enabled=parse_bool(os.getenv("AURIX_GENERATIVE_ENABLED", "false")),
            generative_context_enabled=parse_bool(os.getenv("AURIX_GENERATIVE_CONTEXT_ENABLED", "false")),
            executive_enabled=parse_bool(os.getenv("AURIX_EXECUTIVE_ENABLED", "false")),
            executive_model_planning_enabled=parse_bool(os.getenv("AURIX_EXECUTIVE_MODEL_PLANNING_ENABLED", "false")),
            speech_context_enabled=parse_bool(os.getenv("AURIX_SPEECH_CONTEXT_ENABLED", "false")),
            speech_recovery_enabled=parse_bool(os.getenv("AURIX_SPEECH_RECOVERY_ENABLED", "false")),
            tts_enabled=parse_bool(
                os.getenv("AURIX_TTS_ENABLED", "true")
            ),

            tts_online_enabled=parse_bool(
                os.getenv("AURIX_TTS_ONLINE_ENABLED", "false")
            ),

            tts_fallback_enabled=parse_bool(
                os.getenv("AURIX_TTS_FALLBACK_ENABLED", "true")
            ),

            tts_offline_voice=os.getenv(
                "AURIX_TTS_OFFLINE_VOICE", ""
            ),
            assistant_name=os.getenv(
                "AURIX_NAME", "AURIX"
            ),

            user_title=os.getenv(
                "AURIX_USER_TITLE", "Sir"
            ),

            environment=os.getenv(
                "AURIX_ENV", "development"
            ).strip().lower(),

            debug=parse_bool(
                os.getenv("AURIX_DEBUG", "false")
            ),

            voice_gender=os.getenv(
                "AURIX_VOICE_GENDER", "female"
            ).strip().lower(),

            personality=os.getenv(
                "AURIX_PERSONALITY", "witty"
            ),

            default_language=os.getenv(
                "AURIX_LANGUAGE", "en-IN"
            ),

            wake_word=os.getenv(
                "AURIX_WAKE_WORD", "Hey Aurix"
            ),

            log_level=os.getenv(
                "AURIX_LOG_LEVEL", "INFO"
            ).strip().upper(),

            log_dir=log_path.resolve(),

            api_key=os.getenv(
                "AURIX_API_KEY", ""
            ),
            conversation_context_enabled=parse_bool(
                os.getenv("AURIX_CONVERSATION_CONTEXT_ENABLED", "false")
            ),
            ml_intent_enabled=parse_bool(
                os.getenv("AURIX_ML_INTENT_ENABLED", "false")
            ),
        )


config = Config.from_env()
