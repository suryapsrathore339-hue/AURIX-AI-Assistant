"""Deterministic desktop commands; execute through CommandRegistry only."""
from functools import partial
from aurix.core.command import Command, CommandCategory, PermissionLevel
from aurix.automation.registry import ApplicationRegistry
from aurix.automation.discovery import ApplicationDiscovery
from aurix.automation.launcher import ApplicationLauncher, LaunchStatus
from aurix.automation.processes import ProcessScanner

PROTECTED = frozenset(('file_explorer', 'task_manager'))
OPERATIONS = ('focus', 'minimize', 'maximize', 'restore', 'close')

def action_specs():
    for app in ApplicationRegistry().all():
        yield app, 'open'
        if app.id not in PROTECTED:
            for action in OPERATIONS:
                yield app, action

def canonical(app, action):
    return f'{action} {app.id.replace("_", " ")}'

def desktop_allowed_actions():
    return frozenset(canonical(app, action) for app, action in action_specs())

class DesktopHandlers:
    def __init__(self):
        self.discovery = ApplicationDiscovery()
        self.launcher = ApplicationLauncher(self.discovery)
        self.scanner = ProcessScanner(self.discovery)
        self._windows = None

    def installed(self):
        names = [app.name for app, path in self.discovery.inventory() if path is not None]
        return 'Discovered applications: ' + (', '.join(names) or 'None') + ', Sir.'

    def running(self):
        ids = {p.application_id for p in self.scanner.scan() if p.verified}
        names = [app.name for app in self.discovery.registry.all() if app.id in ids]
        return 'Verified running applications: ' + (', '.join(names) or 'None') + ', Sir.'

    def execute(self, app, action):
        if action == 'open':
            result = self.launcher.launch(app.id)
            if result.status is LaunchStatus.LAUNCHED:
                return f'{app.name} launch requested, Sir.'
            return f'{app.name}: {result.reason} Sir.'
        if self._windows is None:
            from aurix.automation.windows import WindowController
            self._windows = WindowController(scanner=self.scanner)
        # Closure is authorized by the central registry before this handler runs.
        # The approval is application-level, not a particular HWND.
        result = self._windows.operate(app.id, action, confirm=lambda _: True) if action == 'close' else self._windows.operate(app.id, action)
        return f'{app.name}: {result.reason} Sir.'

def register_desktop_commands(registry, handlers=None):
    handlers = DesktopHandlers() if handlers is None else handlers
    for name, handler in (('show installed applications', handlers.installed), ('show running applications', handlers.running)):
        registry.register(Command(name=name, handler=handler, category=CommandCategory.SYSTEM,
                                  description=name.capitalize(), permission=PermissionLevel.READ_ONLY))
    for app, action in action_specs():
        name = canonical(app, action)
        names = (app.id.replace('_', ' '), app.name, *app.aliases)
        aliases = {registry.normalize(f'{action} {alias}') for alias in names}
        if action == 'open':
            aliases.update(registry.normalize(f'{alias} {verb}') for alias in names for verb in ('kholo', 'खोलो'))
        aliases.discard(name)
        registry.register(Command(name=name, handler=partial(handlers.execute, app, action),
                                  category=CommandCategory.AUTOMATION,
                                  description=f'{action.capitalize()} {app.name}' + (' (may interrupt work or show save prompts)' if action == 'close' else ''),
                                  aliases=tuple(sorted(aliases)),
                                  permission=PermissionLevel.SENSITIVE if action == 'close' else PermissionLevel.STANDARD))
