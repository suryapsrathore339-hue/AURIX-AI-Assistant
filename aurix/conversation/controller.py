from time import monotonic

from aurix.config import config
from aurix.handlers.memory import MemoryResponse, is_memory_command
from aurix.handlers.personalization import is_personalization_command
from aurix.audio.stream import AudioStream
from aurix.wakeword.detector import WakeWordDetector

from aurix.conversation.states import (
    ConversationState,
    ConversationStateMachine
)

from aurix.core.logger import get_logger


logger = get_logger("conversation.controller")


class ConversationController:

    def __init__(
        self,
        assistant,
        voice,
        response,
        detector=None,
        stream_factory=None,
        clock=None
    ):

        self.assistant = assistant
        self.voice = voice
        self.response = response

        self.detector = (
            detector
            if detector is not None
            else WakeWordDetector()
        )

        self._stream_factory = (
            stream_factory
            if stream_factory is not None
            else AudioStream
        )

        self._clock = (
            clock
            if clock is not None
            else monotonic
        )

        self.machine = ConversationStateMachine()

        self._active = False

    @property
    def state(self) -> ConversationState:

        return self.machine.state

    @property
    def is_active(self) -> bool:

        return self._active

    def _transition(
        self,
        state: ConversationState
    ) -> None:

        previous = self.state

        self.machine.transition(state)

        logger.info(
            "Conversation state: %s -> %s",
            previous.value,
            state.value
        )

    def wait_for_wake_word(
        self,
        timeout: float
    ) -> bool:

        self.detector.reset()

        deadline = self._clock() + timeout

        print(
            f"\nWaiting for wake word: {config.wake_word}",
            flush=True
        )

        with self._stream_factory() as stream:

            while self._active:

                remaining = deadline - self._clock()

                if remaining <= 0:

                    print(
                        "Wake word monitoring timed out.",
                        flush=True
                    )

                    return False

                chunk = stream.read(
                    timeout=min(0.5, remaining)
                )

                if chunk is None:
                    continue

                result = self.detector.predict(chunk)

                if result.detected:

                    print(
                        "\nWake word detected!",
                        flush=True
                    )

                    print(
                        f"Detection score: "
                        f"{result.score:.3f}",
                        flush=True
                    )

                    return True

        return False

    def handle_conversation(self) -> None:
        clear_context = getattr(self.assistant, "clear_context", None)
        if callable(clear_context):
            clear_context()
        try:
            self._handle_conversation()
        finally:
            if callable(clear_context):
                clear_context()

    def _handle_conversation(self) -> None:

        self._transition(
            ConversationState.SPEAKING
        )

        self.response.respond(
            "At your service, Sir. "
            "What can I do for you?",
            sensitive=True
        )

        deadline = (
            self._clock()
            + config.conversation_timeout
        )

        for turn in range(
            config.conversation_max_turns
        ):

            if not self._active:
                break

            remaining = deadline - self._clock()

            if remaining <= 0:

                print(
                    "Conversation timed out.",
                    flush=True
                )

                break

            self._transition(
                ConversationState.LISTENING
            )

            duration = min(
                config.audio_duration,
                remaining
            )

            print(
                f"\nConversation turn: "
                f"{turn + 1}/"
                f"{config.conversation_max_turns}",
                flush=True
            )

            print(
                f"Listening for {duration:g} seconds...",
                flush=True
            )

            print(
                "Speak your command now.",
                flush=True
            )

            result = self.voice.listen(
                duration=duration
            )

            self._transition(
                ConversationState.PROCESSING
            )

            print(
                "\nAudio processing completed.",
                flush=True
            )

            command = ""
            if not result.is_silent and result.has_text:
                command = self.voice.normalize_text(result.text)
                if is_memory_command(result.text) or is_memory_command(command):
                    self._transition(ConversationState.SPEAKING)
                    print("Access denied, Sir. Type memory commands explicitly.", flush=True)
                    break
                if is_personalization_command(result.text) or is_personalization_command(command):
                    self._transition(ConversationState.SPEAKING)
                    print("Access denied, Sir. Type personalization commands explicitly.", flush=True)
                    break

            print(
                f"Recognized: {result.text!r}",
                flush=True
            )

            print(
                f"Language: {result.language}",
                flush=True
            )

            print(
                f"Silent audio: {result.is_silent}",
                flush=True
            )

            print(
                f"RTF: {result.real_time_factor:.3f}",
                flush=True
            )

            if result.is_silent or not result.has_text:

                self._transition(
                    ConversationState.SPEAKING
                )

                self.response.respond(
                    "I did not hear anything clearly, Sir.",
                    sensitive=True
                )

                break

            print(
                f"Normalized command: {command!r}",
                flush=True
            )

            if not command:
                break

            if command in {
                "stop listening",
                "disable wake word",
                "exit voice mode"
            }:

                self._active = False

                self._transition(
                    ConversationState.SPEAKING
                )

                self.response.respond(
                    "Microphone monitoring disabled, Sir.",
                    sensitive=True
                )

                break

            if command in {
                "goodbye",
                "go to sleep",
                "standby",
                "thank you"
            }:

                self._transition(
                    ConversationState.SPEAKING
                )

                self.response.respond(
                    "Returning to standby, Sir.",
                    sensitive=True
                )

                break

            print(
                "Executing command...",
                flush=True
            )

            if config.speech_recovery_enabled:
                answer = self.assistant.process_command(command, spoken=True)
            else:
                answer = self.assistant.process_command(command)

            self._transition(
                ConversationState.SPEAKING
            )

            if isinstance(answer, MemoryResponse):
                print(f"AURIX > {answer}", flush=True)
            else:
                self.response.respond(
                    answer,
                    sensitive=True
                )

            if not config.conversation_followup:
                break

            deadline = (
                self._clock()
                + config.conversation_timeout
            )

        self._transition(
            ConversationState.STANDBY
        )

        if self._active:

            print(
                "\nReturning to wake word standby...",
                flush=True
            )

    def run(self) -> None:

        if self.state != ConversationState.IDLE:
            return

        self._active = True

        self._transition(
            ConversationState.STANDBY
        )

        try:

            print(
                "Loading wake word model...",
                flush=True
            )

            self.detector.load_model()

            print(
                "Wake word model loaded successfully.",
                flush=True
            )

            while self._active:

                detected = self.wait_for_wake_word(
                    timeout=config.wake_activation_timeout
                )

                if not detected:
                    break

                self.handle_conversation()

        except KeyboardInterrupt:

            print(
                "\nVoice monitoring interrupted.",
                flush=True
            )

            logger.info(
                "Voice monitoring interrupted."
            )

        except Exception as error:

            self._transition(
                ConversationState.ERROR
            )

            logger.exception(
                "Conversation failed."
            )

            print(
                f"\nError type: {type(error).__name__}",
                flush=True
            )

            print(
                f"Error details: {error}",
                flush=True
            )

            if error.__cause__ is not None:

                print(
                    f"Underlying cause: {error.__cause__}",
                    flush=True
                )

            self.response.respond(
                "Voice interaction is unavailable. "
                "Returning to terminal mode.",
                speak=False
            )

        finally:

            self._active = False

            try:

                self.detector.reset()

            except Exception:

                logger.warning(
                    "Wake word model reset failed."
                )

            if self.state not in {
                ConversationState.IDLE,
                ConversationState.STOPPED
            }:

                self._transition(
                    ConversationState.IDLE
                )

            print(
                "Microphone monitoring stopped.",
                flush=True
            )

    def stop(self) -> None:

        self._active = False

    def close(self) -> None:

        self.stop()

        if self.state != ConversationState.STOPPED:

            self._transition(
                ConversationState.STOPPED
            )

        try:

            self.detector.close()

        except Exception:

            logger.warning(
                "Wake word detector cleanup failed."
            )
