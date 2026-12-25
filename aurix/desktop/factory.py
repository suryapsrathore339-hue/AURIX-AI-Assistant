"""Desktop bootstrap matching the terminal's opt-in handlers."""
import json
from pathlib import Path
from types import SimpleNamespace


def create_assistant(confirmation_callback=None):
    from aurix.config import config
    from aurix.core.assistant import Aurix
    from aurix.core.security import SecurityManager
    from aurix.core.logger import get_logger
    from aurix.handlers.desktop import desktop_allowed_actions
    from aurix.handlers.filesystem import FilesystemHandler
    from aurix.handlers.system_control import SystemControlHandler
    from aurix.handlers.device_intelligence import DeviceIntelligenceHandler
    from aurix.handlers.memory import MemoryHandler
    from aurix.handlers.personalization import PersonalizationHandler

    if confirmation_callback is None:
        return Aurix(security=SecurityManager(), desktop_enabled=False)

    def confirm_prompt(prompt):
        if not isinstance(prompt, str) or not prompt.strip():
            return False
        try:
            return confirmation_callback(SimpleNamespace(
                name="Explicit confirmation", description=prompt)) is True
        except Exception:
            return False

    security = SecurityManager(allowed_actions=desktop_allowed_actions(),
                               confirmation_callback=confirmation_callback)
    logger = get_logger("desktop.factory")
    try:
        roots = json.loads(config.filesystem_roots_json)
        if not isinstance(roots, dict):
            raise ValueError("Expected root mapping")
        filesystem = FilesystemHandler(roots, confirm=confirm_prompt)
    except (ValueError, TypeError, OSError):
        logger.warning("Invalid filesystem configuration; access disabled.")
        filesystem = FilesystemHandler({})
    system_control = SystemControlHandler(confirm=lambda op: confirm_prompt(
        f"Simulate {op}? No actual power action."))
    device_intelligence = DeviceIntelligenceHandler(confirm=lambda url: confirm_prompt(
        f"Navigate to {url}?"))
    memory = MemoryHandler()
    personalization = PersonalizationHandler()
    if config.memory_enabled:
        try:
            from aurix.memory import MemoryController
            memory_dir = Path.home() / ".aurix"
            memory_dir.mkdir(exist_ok=True)
            controller = MemoryController(memory_dir / "memory.sqlite3",
                                          enabled=True, confirm=confirm_prompt)
            memory = MemoryHandler(controller)
            if config.personalization_enabled:
                from aurix.personalization import ProfileController, ContextRetriever
                profile = ProfileController(controller, enabled=True)
                context = ContextRetriever(controller, enabled=True) if config.personal_context_enabled else None
                personalization = PersonalizationHandler(profile, context)
        except (ImportError, OSError, ValueError):
            logger.warning("Local memory initialization unavailable.")
            memory = MemoryHandler()
            personalization = PersonalizationHandler()
    return Aurix(security=security, desktop_enabled=True, filesystem=filesystem,
                 system_control=system_control, device_intelligence=device_intelligence,
                 memory=memory, personalization=personalization,
                 spoken_advisory=True)
