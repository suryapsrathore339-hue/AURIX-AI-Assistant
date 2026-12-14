"""Immutable approved application definitions."""
from dataclasses import dataclass
import re

@dataclass(frozen=True, slots=True)
class Application:
    id: str
    name: str
    executable: str
    aliases: tuple[str, ...]
    process_names: tuple[str, ...]
    locations: tuple[tuple[str, str], ...]

    def __post_init__(self):
        if not isinstance(self.id, str) or not re.fullmatch(r'[a-z][a-z0-9_]*', self.id):
            raise ValueError('Invalid application ID')
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError('Invalid name')
        for value in (self.executable, *self.process_names):
            if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_.-]+\.exe', value, re.I):
                raise ValueError('Invalid executable name')
        for values in (self.aliases, self.process_names, self.locations):
            if not isinstance(values, tuple) or not values:
                raise ValueError('Expected nonempty tuple')
        if any(not isinstance(a, str) or not a.strip() for a in self.aliases):
            raise ValueError('Invalid alias')
        for location in self.locations:
            if not isinstance(location, tuple) or len(location) != 2 or not all(isinstance(v, str) and v for v in location):
                raise ValueError('Invalid location')
