import os
import stat
from pathlib import Path, PureWindowsPath
from types import MappingProxyType
from .models import AuthorizedRoot, PathDenied


BLOCKED = frozenset({'windows', 'program files', 'program files (x86)',
                     'appdata', '.ssh', '.gnupg', '.git', '.aws', '.azure',
                     '.config', 'credentials', 'secrets', 'system volume information'})


def check_component(name: str) -> None:
    lower = name.casefold()
    if (not name or name in ('.', '..') or name.endswith((' ', '.'))
            or any(ord(c) < 32 or c in '<>:"|?*/\\' for c in name)
            or PureWindowsPath(name).is_reserved()
            or lower in BLOCKED or lower.startswith(('.env', 'id_rsa', 'id_ed25519'))
            or lower in {'credentials.json', 'secrets.json', 'ntuser.dat'}
            or lower.endswith(('.pem', '.key', '.pfx', '.p12', '.kdbx'))):
        raise PathDenied('Disallowed path component.')


def inspect(path: Path):
    info = path.lstat()
    if (stat.S_ISLNK(info.st_mode) or
            getattr(info, 'st_file_attributes', 0) & 0x400):
        raise PathDenied('Links and reparse points are not allowed.')
    if not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)):
        raise PathDenied('Unsupported filesystem object.')
    if stat.S_ISREG(info.st_mode) and info.st_nlink != 1:
        raise PathDenied('Hard-linked files are not allowed.')
    return info


def check_absolute(path: Path) -> Path:
    if not path.is_absolute() or path.anchor.startswith('\\\\'):
        raise PathDenied('Local absolute path required.')
    current = Path(path.anchor)
    for part in path.parts[1:]:
        check_component(part)
        current = current / part
        inspect(current)
    resolved = path.resolve(strict=True)
    if resolved != path:
        raise PathDenied('Unexpected path redirection.')
    return resolved


class RootPolicy:
    """Roots are supplied explicitly by trusted application configuration."""
    def __init__(self, roots):
        entries = {}
        for name, raw in roots.items():
            if not isinstance(name, str) or not name.isidentifier():
                raise PathDenied('Invalid root alias.')
            key = name.casefold()
            if key in entries:
                raise PathDenied('Duplicate root alias.')
            try:
                path = check_absolute(Path(raw))
                if not path.is_dir() or path == Path(path.anchor) or path == Path.home():
                    raise PathDenied('Root must be a specific directory.')
            except (OSError, RuntimeError, TypeError, ValueError) as exc:
                raise PathDenied('Invalid authorized root.') from exc
            entries[key] = AuthorizedRoot(key, path)
        self.roots = MappingProxyType(entries)

    def get(self, name):
        if not isinstance(name, str) or name.casefold() not in self.roots:
            raise PathDenied('Unknown authorized root.')
        return self.roots[name.casefold()]
