import json
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from aurix.config import config
from aurix.core.assistant import Aurix
from aurix.core.command import Command
from aurix.core.logger import setup_logging
from aurix.core.security import SecurityManager
from aurix.handlers.desktop import desktop_allowed_actions
from aurix.handlers.memory import MemoryHandler, MemoryResponse, is_memory_command
from aurix.handlers.response_types import GeneratedResponse
from aurix.handlers.personalization import PersonalizationHandler, is_personalization_command, is_social_command

from aurix.core.exceptions import (
    AudioError,
    SpeechRecognitionError
)

from aurix.speech.controller import VoiceController

from aurix.tts.manager import TTSManager
from aurix.tts.controller import ResponseController

from aurix.conversation.controller import (
    ConversationController
)


console = Console()


def confirm_action(command: Command) -> bool:

    console.print(
        f"\nConfirmation required: {command.description}",
        markup=False
    )

    answer = console.input(
        "Type YES to continue: "
    )

    return answer.strip() == "YES"


def handle_tts_command(
    user_input: str,
    manager: TTSManager,
    response: ResponseController
) -> bool:

    command = user_input.lower().strip()

    if command == "/tts on":

        manager.enable()

        response.respond(
            "Voice output enabled.",
            sensitive=False
        )

        return True

    if command == "/tts off":

        manager.disable()

        response.respond(
            "Voice output disabled.",
            speak=False
        )

        return True

    if command == "/tts online":

        console.print(
            "Online speech synthesis sends permitted "
            "response text to an external service."
        )

        answer = console.input(
            "Type YES to enable online synthesis: "
        )

        if answer.strip() == "YES":

            manager.set_online_mode(True)

            response.respond(
                "Online voice synthesis enabled.",
                sensitive=False
            )

        else:

            response.respond(
                "Online voice activation cancelled.",
                speak=False
            )

        return True

    if command == "/tts offline":

        manager.set_online_mode(False)

        response.respond(
            "Offline voice mode activated."
        )

        return True

    if command == "/tts status":

        console.print(
            "\nText-to-Speech Configuration",
            style="bold cyan"
        )

        console.print(
            f"Voice enabled: {manager.enabled}"
        )

        console.print(
            f"Online permitted: {manager.online_enabled}"
        )

        console.print(
            f"Fallback enabled: {manager.fallback_enabled}"
        )

        if manager.last_result is not None:

            result = manager.last_result

            console.print(
                f"Last backend: {result.backend}"
            )

            console.print(
                f"Last voice: {result.voice}"
            )

            console.print(
                f"Last duration: {result.total_time:.3f}s"
            )

        else:

            console.print(
                "No recent speech result."
            )

        return True

    if command == "/tts test":

        response.respond(
            "All voice systems are operational, Sir. "
            "At least the important ones.",
            sensitive=False
        )

        return True

    if command.startswith("/tts"):

        console.print(
            "\nAvailable TTS commands:\n"
            "/tts on\n"
            "/tts off\n"
            "/tts online\n"
            "/tts offline\n"
            "/tts status\n"
            "/tts test"
        )

        return True

    return False


def handle_wake_command(
    user_input: str,
    conversation: ConversationController
) -> bool:

    command = user_input.lower().strip()

    if command == "/wake on":

        console.print(
            "\nContinuous microphone monitoring "
            "will be enabled.",
            style="yellow"
        )

        console.print(
            "Wake word detection is performed locally."
        )

        console.print(
            f"Wake word: {config.wake_word}"
        )

        console.print(
            "Press Ctrl+C to return to terminal mode."
        )

        console.print(
            "Say 'stop listening' during a conversation "
            "to disable monitoring."
        )

        answer = console.input(
            "Type YES to activate: "
        )

        if answer.strip() != "YES":

            console.print(
                "Microphone activation cancelled."
            )

            return True

        console.print(
            "\nStarting wake word monitoring...",
            style="green"
        )

        conversation.run()

        console.print(
            "Microphone monitoring disabled.",
            style="yellow"
        )

        return True

    if command == "/wake off":

        conversation.stop()

        console.print(
            "Microphone monitoring disabled."
        )

        return True

    if command == "/wake status":

        console.print(
            "\nWake Word Configuration",
            style="bold cyan"
        )

        console.print(
            f"State: {conversation.state.value}"
        )

        console.print(
            f"Monitoring: {conversation.is_active}"
        )

        console.print(
            f"Model: {config.wake_model}"
        )

        console.print(
            f"Threshold: {config.wake_threshold}"
        )

        console.print(
            f"Confirmation frames: {config.wake_confirmation_frames}"
        )

        console.print(
            f"Cooldown: {config.wake_cooldown}s"
        )

        console.print(
            f"Follow-up: {config.conversation_followup}"
        )

        console.print(
            f"Conversation timeout: "
            f"{config.conversation_timeout}s"
        )

        console.print(
            f"Maximum turns: "
            f"{config.conversation_max_turns}"
        )

        console.print(
            f"Standby timeout: "
            f"{config.wake_activation_timeout}s"
        )

        return True

    if command.startswith("/wake"):

        console.print(
            "\nAvailable wake word commands:\n"
            "/wake on\n"
            "/wake off\n"
            "/wake status"
        )

        return True

    return False


def present_answer(answer, response, output_console):
    if isinstance(answer, MemoryResponse):
        # Literal local rendering, bypassing TTS and normal response handling.
        output_console.print(Text(f"AURIX > {answer}"))
    else:
        if isinstance(answer, GeneratedResponse):
            output_console.print(Text("Local AI | Advisory response; no actions executed.", style="dim"))
        response.respond(answer, sensitive=True)


def main():

    setup_logging()

    security = SecurityManager(
        allowed_actions=desktop_allowed_actions(),
        confirmation_callback=confirm_action
    )

    from aurix.handlers.filesystem import FilesystemHandler

    def confirm_file(prompt):
        console.print(Text(prompt))
        try:
            return console.input("Type YES to continue: ") == "YES"
        except (EOFError, KeyboardInterrupt):
            return False

    try:
        roots = json.loads(config.filesystem_roots_json)
        if not isinstance(roots, dict):
            raise ValueError("Expected root mapping")
        filesystem = FilesystemHandler(roots, confirm=confirm_file)
    except (ValueError, TypeError, OSError):
        console.print("Invalid filesystem configuration; access disabled.")
        filesystem = FilesystemHandler({})

    from aurix.handlers.system_control import SystemControlHandler
    system_control = SystemControlHandler(confirm=lambda op: confirm_file(f"Simulate {op}? No actual power action."))

    from aurix.handlers.device_intelligence import DeviceIntelligenceHandler
    device_intelligence = DeviceIntelligenceHandler(confirm=lambda url: confirm_file(f"Navigate to {url}?"))

    memory = MemoryHandler()
    personalization = PersonalizationHandler()
    if config.memory_enabled:
        try:
            from aurix.memory import MemoryController
            memory_dir = Path.home() / ".aurix"
            memory_dir.mkdir(exist_ok=True)
            memory_controller = MemoryController(
                memory_dir / "memory.sqlite3", enabled=True, confirm=confirm_file
            )
            memory = MemoryHandler(memory_controller)
            if config.personalization_enabled:
                from aurix.personalization import ProfileController, ContextRetriever
                profile = ProfileController(memory_controller, enabled=True)
                context = ContextRetriever(memory_controller, enabled=True) if config.personal_context_enabled else None
                personalization = PersonalizationHandler(profile, context)
        except (ImportError, OSError, ValueError):
            console.print("Local memory initialization unavailable; memory disabled.", markup=False)

    assistant = Aurix(
        security=security,
        desktop_enabled=True,
        filesystem=filesystem,
        system_control=system_control,
        device_intelligence=device_intelligence,
        memory=memory,
        personalization=personalization
    )

    voice = VoiceController()

    tts = TTSManager()

    response = ResponseController(
        console=console,
        tts=tts
    )

    conversation = ConversationController(
        assistant=assistant,
        voice=voice,
        response=response
    )

    console.print(
        Panel.fit(
            f"[bold cyan]{config.assistant_name}[/]\n"
            f"Version: {config.version}\n"
            "Autonomous Unified Response and "
            "Intelligence eXecutive\n\n"

            "Interface: Text and Voice\n"
            "Security: Enabled\n"
            f"Local AI: {'Enabled (typed advisory)' if config.generative_enabled else 'Disabled'}\n"
            "Wake word monitoring: Disabled\n\n"

            "[bold cyan]Voice Input[/]\n"
            "/voice       - Speak a command\n\n"

            "[bold cyan]Wake Word Controls[/]\n"
            "/wake on     - Enable monitoring\n"
            "/wake off    - Disable monitoring\n"
            "/wake status - Wake word configuration\n\n"

            "[bold cyan]Voice Output Controls[/]\n"
            "/tts on      - Enable speech\n"
            "/tts off     - Disable speech\n"
            "/tts online  - Neural voice\n"
            "/tts offline - Local voice\n"
            "/tts status  - Voice configuration\n"
            "/tts test    - Test voice\n\n"

            "[bold cyan]General Controls[/]\n"
            "help         - Available commands\n"
            "version      - Current version\n"
            "exit         - Close AURIX",

            border_style="cyan",
            title="AURIX Intelligence System"
        )
    )

    try:

        response.respond(
            assistant.personality.greet(),
            sensitive=True
        )

        while True:

            raw_input = console.input(
                "\n[bold green]You > [/]"
            )

            if len(raw_input) > 500:
                assistant.clear_context()

                response.respond(
                    "Input exceeds the maximum length.",
                    speak=False
                )

                continue

            # Preserve the original typed memory request so edge controls
            # cannot be removed before strict validation.
            if (is_memory_command(raw_input) or is_personalization_command(raw_input)
                    or (personalization.enabled and is_social_command(raw_input))):
                answer = assistant.process_command(raw_input, typed=True)
                present_answer(answer, response, console)
                continue

            user_input = raw_input.strip()

            if not user_input:
                assistant.clear_context()

                continue

            if user_input.lower() in {
                "exit",
                "quit",
                "bye"
            }:

                response.respond(
                    assistant.personality.goodbye(),
                    sensitive=True
                )

                break

            if user_input.startswith("/"):
                assistant.clear_context()

            if handle_tts_command(
                user_input,
                tts,
                response
            ):

                continue

            if handle_wake_command(
                user_input,
                conversation
            ):

                continue

            spoken = user_input.lower() == "/voice"
            if spoken:
                assistant.clear_generative_context()

                console.print(
                    f"Listening for "
                    f"{config.audio_duration:g} seconds...",
                    style="yellow"
                )

                try:

                    result = voice.listen()

                    if (
                        result.is_silent
                        or not result.has_text
                    ):

                        response.respond(
                            "I did not hear anything clearly.",
                            sensitive=False
                        )

                        continue

                    user_input = voice.normalize_text(result.text)
                    if is_memory_command(result.text) or is_memory_command(user_input):
                        # Refuse reserved voice requests without echoing their contents.
                        assistant.clear_context()
                        console.print(Text("Access denied, Sir. Type memory commands explicitly."))
                        continue

                    if is_personalization_command(result.text) or is_personalization_command(user_input):
                        assistant.clear_context()
                        console.print(Text("Access denied, Sir. Type personalization commands explicitly."))
                        continue

                    console.print(
                        Text(
                            f"Recognized: {result.text}"
                        )
                    )

                    console.print(
                        Text(
                            f"Language: {result.language} | "
                            f"RTF: {result.real_time_factor:.3f}"
                        )
                    )

                    if not user_input:

                        continue

                except (
                    AudioError,
                    SpeechRecognitionError,
                    ValueError
                ) as error:

                    console.print(
                        Text(
                            f"Voice input error: {error}",
                            style="red"
                        )
                    )

                    continue

            if spoken and config.speech_recovery_enabled:
                answer = assistant.process_command(user_input, spoken=True)
            else:
                answer = assistant.process_command(user_input) if spoken else assistant.process_command(raw_input, typed=True)

            if spoken:
                assistant.clear_context()

            present_answer(answer, response, console)

    except (KeyboardInterrupt, EOFError):

        console.print(
            "\nAURIX going offline.",
            style="yellow"
        )

    finally:

        assistant.clear_context()
        assistant.clear_generative_context()

        try:

            conversation.close()

        finally:

            response.close()


if __name__ == "__main__":

    main()
