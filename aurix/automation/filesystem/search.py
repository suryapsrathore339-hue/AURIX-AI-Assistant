"""Bounded, local-only search. Results are snapshots, not access tokens."""
import heapq
import math
import os
import stat
import time
from dataclasses import dataclass
from pathlib import Path
from .models import PathDenied
from .policy import check_component


@dataclass(frozen=True, slots=True)
class SearchQuery:
    name: str = ''
    extension: str = ''
    min_size: int = 0
    modified_after: float = 0
    order: str = 'relevance'
    limit: int = 10
    max_entries: int = 50000
    max_depth: int = 15
    timeout: float = 5.0

    def __post_init__(self):
        for value in (self.name, self.extension):
            if not isinstance(value, str) or len(value) > 255:
                raise ValueError('Invalid search text')
            if value:
                check_component(value)
                if '/' in value or '\\' in value:
                    raise ValueError('Search text must not be a path')
        if self.extension and (not self.extension.startswith('.') or len(self.extension) < 2):
            raise ValueError('Extension must start with a dot')
        for value, low, high in ((self.limit,1,100),(self.max_entries,1,50000),
                                 (self.max_depth,0,15),(self.min_size,0,2**63-1)):
            if type(value) is not int or not low <= value <= high:
                raise ValueError('Invalid search limit')
        for value, low, high in ((self.timeout,0,5),(self.modified_after,0,1e12)):
            if type(value) not in (int,float) or not low <= value <= high or not math.isfinite(value):
                raise ValueError('Invalid search time')
        if self.timeout == 0 or self.order not in ('relevance','recent','largest'):
            raise ValueError('Invalid search mode')


@dataclass(frozen=True, slots=True)
class FileMatch:
    relative: str
    size: int
    modified: float
    score: int


@dataclass(frozen=True, slots=True)
class SearchResult:
    matches: tuple[FileMatch, ...]
    visited: int
    candidates: int
    skipped: int
    complete: bool
    reasons: tuple[str, ...]
    elapsed_ms: float


class FileSearch:
    def __init__(self, resolver, clock=time.monotonic):
        self.resolver = resolver
        self.clock = clock

    def search(self, root_name, query=SearchQuery(), relative=''):
        if not isinstance(query, SearchQuery):
            raise TypeError('Expected SearchQuery')
        start = self.clock()
        base = self.resolver.resolve(root_name, relative)
        if not base.path.is_dir():
            raise PathDenied('Search requires a directory')
        heap = []
        visited = candidates = skipped = 0
        reasons = set()
        stopped = False
        needle = query.name.casefold()
        extension = query.extension.casefold()

        def budget():
            nonlocal stopped
            if self.clock() - start >= query.timeout:
                reasons.add('timeout')
                stopped = True
            if visited >= query.max_entries:
                reasons.add('entry_limit')
                stopped = True
            return stopped

        def walk(folder, depth):
            nonlocal visited, candidates, skipped
            if budget():
                return
            try:
                checked = self.resolver.resolve(root_name, folder)
                with os.scandir(checked.path) as entries:
                    for entry in entries:
                        if budget():
                            return
                        visited += 1
                        rel = f"{folder}/{entry.name}" if folder else entry.name
                        try:
                            try:
                                check_component(entry.name)
                            except PathDenied:
                                skipped += 1
                                continue
                            if entry.name.startswith('.'):
                                skipped += 1
                                continue
                            # Windows hidden/reparse attributes require inspection.
                            info = entry.stat(follow_symlinks=False) if os.name == 'nt' else None
                            if info is not None and getattr(info,'st_file_attributes',0) & 0x402:
                                skipped += 1
                                continue
                            if entry.is_symlink():
                                skipped += 1
                                continue
                            if entry.is_dir(follow_symlinks=False):
                                if depth < query.max_depth:
                                    walk(rel, depth+1)
                                else:
                                    reasons.add('depth_limit')
                                if stopped:
                                    return
                                continue
                            name = entry.name.casefold()
                            stem = Path(name).stem
                            if extension and Path(name).suffix != extension:
                                continue
                            score = 0
                            if needle:
                                if needle in (name, stem): score = 100
                                elif name.startswith(needle): score = 80
                                elif needle in name: score = 60
                                else: continue
                            candidates += 1
                            info = info if info is not None else entry.stat(follow_symlinks=False)
                            # Windows DirEntry stat may omit hard-link counts.
                            if os.name == "nt":
                                info = os.lstat(entry.path)
                            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or getattr(info,'st_file_attributes',0) & 0x402:
                                skipped += 1
                                continue
                            if info.st_size < query.min_size or info.st_mtime < query.modified_after:
                                continue
                            match = FileMatch(rel, info.st_size, info.st_mtime, score)
                            primary = {'relevance':score,'recent':info.st_mtime,'largest':info.st_size}[query.order]
                            key = (primary, info.st_mtime, rel.casefold(), rel)
                            item = (key, match)
                            if len(heap) < query.limit:
                                heapq.heappush(heap,item)
                            elif key > heap[0][0]:
                                heapq.heapreplace(heap,item)
                        except PathDenied:
                            skipped += 1
                            reasons.add('unverified_entry')
                        except OSError:
                            skipped += 1
                            reasons.add('io_error')
            except (OSError, PathDenied):
                skipped += 1
                reasons.add('unavailable_directory')

        walk(relative, 0)
        if self.clock() - start >= query.timeout:
            reasons.add('timeout')
        verified = []
        for _, match in sorted(heap, reverse=True):
            if self.clock() - start >= query.timeout:
                reasons.add('timeout')
                break
            try:
                path = self.resolver.resolve(root_name, match.relative).path
                info = path.lstat()
                if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                    or getattr(info, 'st_file_attributes', 0) & 0x402
                    or info.st_size != match.size or info.st_mtime != match.modified):
                    raise PathDenied('Candidate changed')
                verified.append(match)
            except (PathDenied, OSError):
                skipped += 1
                reasons.add('unverified_entry')
        return SearchResult(tuple(verified),
                            visited,candidates,skipped,not reasons,tuple(sorted(reasons)),
                            (self.clock()-start)*1000)
