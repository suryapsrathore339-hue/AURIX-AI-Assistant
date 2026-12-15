import os
import stat
import shutil
from dataclasses import dataclass
from time import perf_counter
from .models import PathDenied
from .policy import inspect

OPEN_TYPES = frozenset({'.pdf','.txt','.docx','.xlsx','.pptx','.png','.jpg','.jpeg'})

@dataclass(frozen=True, slots=True)
class OperationResult:
    operation: str
    status: str
    reason: str
    elapsed_ms: float
    size: int | None = None
    modified_ns: int | None = None


def identity(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_mode, info.st_nlink)


class FileOperations:
    def __init__(self, resolver, confirm=None, opener=None):
        self.resolver = resolver
        self.confirm = confirm
        self.opener = opener

    def execute(self, operation, root, source, destination=None, *, destination_root=None):
        start = perf_counter()
        def result(status, reason, info=None):
            return OperationResult(operation, status, reason, (perf_counter()-start)*1000,
                                   info.st_size if info else None, info.st_mtime_ns if info else None)
        if operation not in ('info','open','mkdir','copy','move','rename'):
            return result('rejected','Unsupported operation.')
        try:
            if not isinstance(source,str) or not source:
                raise PathDenied('Explicit relative path required.')
            src = self.resolver.resolve(root, source, allow_missing=operation=='mkdir')
            if operation == 'mkdir':
                if src.exists:
                    return result('conflict','Destination exists.')
                dst = src
                original = None
            else:
                original = inspect(src.path)
                if not stat.S_ISREG(original.st_mode):
                    raise PathDenied('Regular file required.')
                if operation == 'info':
                    return result('completed','Metadata retrieved.',original)
                if operation == 'open':
                    if src.path.suffix.casefold() not in OPEN_TYPES:
                        raise PathDenied('Unsupported document type.')
                    opener = self.opener or getattr(os,'startfile',None)
                    if opener is None:
                        return result('rejected','Document opening unavailable.')
                    fresh = self.resolver.resolve(root,source)
                    if fresh.path != src.path or identity(inspect(fresh.path)) != identity(original):
                        return result('stale','Source changed.')
                    opener(str(fresh.path))
                    return result('requested','Document opening requested.')
                if not isinstance(destination,str) or not destination:
                    raise PathDenied('Explicit destination required.')
                dst = self.resolver.resolve(destination_root if destination_root is not None else root,destination,allow_missing=True)
                if dst.exists:
                    return result('conflict','Destination exists.')
                if operation == 'rename' and dst.path.parent != src.path.parent:
                    raise PathDenied('Rename requires same directory.')
                if operation in ('move','rename') and os.name != 'nt':
                    return result('rejected','No-overwrite rename supported only on Windows.')
            parent = inspect(dst.path.parent)
            if original is not None and operation in ('move','rename') and original.st_dev != parent.st_dev:
                return result('rejected','Cross-volume move unsupported.')
            prompt = f'{operation}: {src.path}' + (f' -> {dst.path}' if operation != 'mkdir' else '')
            try:
                approved = self.confirm is not None and self.confirm(prompt) is True
            except (Exception, KeyboardInterrupt):
                approved = False
            if not approved:
                return result('cancelled','Explicit confirmation required.')
            fresh = self.resolver.resolve(root,source,allow_missing=operation=='mkdir')
            target = fresh if operation=='mkdir' else self.resolver.resolve(destination_root if destination_root is not None else root,destination,allow_missing=True)
            if target.exists:
                return result('conflict','Destination exists.')
            if target.path != dst.path or fresh.path != src.path or identity(inspect(target.path.parent))[:2] != identity(parent)[:2]:
                return result('stale','Path changed.')
            if original is not None and identity(inspect(fresh.path)) != identity(original):
                return result('stale','Source changed.')
            if operation == 'mkdir':
                target.path.mkdir()
            elif operation == 'copy':
                with fresh.path.open('rb') as reader:
                    if identity(os.fstat(reader.fileno())) != identity(original):
                        return result('stale','Source changed.')
                    with target.path.open('xb') as writer:
                        shutil.copyfileobj(reader,writer,length=1024*1024)
                    if identity(os.fstat(reader.fileno())) != identity(original):
                        return result('failed','Source changed during copy; destination may be incomplete.')
            else:
                os.rename(fresh.path,target.path)
            return result('completed','Operation completed.')
        except FileExistsError:
            return result('conflict','Destination exists.')
        except PathDenied:
            return result('rejected','Path authorization failed.')
        except (OSError, RuntimeError, ValueError):
            return result('failed','Operation failed; a partial copy may remain.')
