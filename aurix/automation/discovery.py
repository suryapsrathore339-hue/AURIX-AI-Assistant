"""Bounded executable discovery; no PATH search or execution."""
import os
from pathlib import Path
from .registry import ApplicationRegistry

class ApplicationDiscovery:
    def __init__(self, registry=None, roots=None):
        self.registry = registry if registry is not None else ApplicationRegistry()
        self._roots = {
            key.upper(): value
            for key, value in (os.environ if roots is None else roots).items()
        }
        self._cache = {}

    def _validate(self, app, root_key, relative):
        try:
            raw = self._roots.get(root_key.upper())
            if not raw:
                return None
            root = Path(raw)
            rel = Path(relative)
            if not root.is_absolute() or rel.is_absolute() or '..' in rel.parts or rel.drive:
                return None
            root = root.resolve(strict=True)
            candidate = root / rel
            resolved = candidate.resolve(strict=True)
            if not resolved.is_relative_to(root) or resolved != candidate:
                return None
            if resolved.name.casefold() != app.executable.casefold() or not resolved.is_file():
                return None
            return resolved
        except (OSError, ValueError, RuntimeError, TypeError):
            return None

    def find(self, alias):
        app = self.registry.get(alias)
        if app is None:
            return None
        cached = self._cache.pop(app.id, None)
        locations = app.locations
        if cached in locations:
            locations = (cached,) + tuple(x for x in locations if x != cached)
        for location in locations:
            path = self._validate(app, *location)
            if path is not None:
                self._cache[app.id] = location
                return path
        return None

    def inventory(self):
        return tuple((app, self.find(app.id)) for app in self.registry.all())
