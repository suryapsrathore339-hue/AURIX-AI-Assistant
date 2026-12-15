from dataclasses import dataclass
from pathlib import Path


class PathDenied(ValueError):
    """A path could not be authorized safely."""


@dataclass(frozen=True, slots=True)
class AuthorizedRoot:
    name: str
    path: Path


@dataclass(frozen=True, slots=True)
class ValidatedPath:
    root: AuthorizedRoot
    path: Path
    exists: bool
