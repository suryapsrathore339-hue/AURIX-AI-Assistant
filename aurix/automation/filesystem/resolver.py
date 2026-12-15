import re
import stat
from .models import PathDenied, ValidatedPath
from .policy import check_absolute, check_component, inspect


class PathResolver:
    def __init__(self, policy):
        self.policy = policy

    def resolve(self, root_name, relative='', *, allow_missing=False):
        """Resolve a root-relative path; only the final component may be missing."""
        if not isinstance(relative, str) or len(relative) > 1024:
            raise PathDenied('Invalid relative path.')
        if relative.startswith(('/', '\\')):
            raise PathDenied('Absolute paths are not allowed.')
        parts = re.split(r'[/\\]', relative) if relative else []
        for part in parts:
            check_component(part)
        root = self.policy.get(root_name)
        try:
            current = check_absolute(root.path)
            if not stat.S_ISDIR(inspect(current).st_mode):
                raise PathDenied('Root is not a directory.')
            for index, part in enumerate(parts):
                current = current / part
                try:
                    info = inspect(current)
                except FileNotFoundError:
                    if allow_missing is True and index == len(parts)-1:
                        parent = check_absolute(current.parent)
                        if not parent.is_relative_to(root.path):
                            raise PathDenied("Parent escaped root.")
                        return ValidatedPath(root, current, False)
                    raise
                if index < len(parts)-1 and not stat.S_ISDIR(info.st_mode):
                    raise PathDenied('Parent is not a directory.')
            canonical = current.resolve(strict=True)
            if canonical != current or not canonical.is_relative_to(root.path):
                raise PathDenied('Path escaped authorized root.')
            return ValidatedPath(root, canonical, True)
        except (OSError, RuntimeError, ValueError) as exc:
            raise PathDenied('Path validation failed.') from exc
