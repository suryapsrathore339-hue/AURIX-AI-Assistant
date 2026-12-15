from aurix.automation.filesystem import RootPolicy, PathResolver, FileSearch, SearchQuery, FileOperations
from aurix.automation.filesystem.parser import parse

HELP = 'Filesystem: show authorized folders; find resume in documents; find pdf files in documents; recent files in documents; large files in documents; show files in documents; file info "a.txt" in documents; open file "a.txt" in documents; create folder "Projects" in documents; copy/move/rename "a.txt" to "b.txt" in documents.'

class FilesystemHandler:
    def __init__(self, roots, confirm=None):
        self.policy = RootPolicy(roots)
        self.resolver = PathResolver(self.policy)
        self.search = FileSearch(self.resolver)
        self.operations = FileOperations(self.resolver, confirm=confirm)

    def handle(self, text):
        try:
            request = parse(text)
            if request is None:
                return None
            if not self.policy.roots:
                return 'Filesystem access is disabled, Sir.'
            if request.operation == 'roots':
                return 'Authorized folders: ' + ', '.join(sorted(self.policy.roots))
            op = request.operation
            if op in ('search','extension','recent','largest','list'):
                query = SearchQuery(name=request.source if op=='search' else '', extension='.'+request.source if op=='extension' else '', order=op if op in ('recent','largest') else 'relevance')
                result = self.search.search(request.root, query)
                lines = [f'{m.relative} ({m.size} bytes)' for m in result.matches]
                return '\n'.join([f'{len(lines)} results; visited {result.visited} entries.', *lines, 'Search complete.' if result.complete else 'Partial search: '+', '.join(result.reasons)])
            result = self.operations.execute(op,request.root,request.source,request.destination or None)
            return f'{result.status}: {result.reason}' + (f' Size: {result.size} bytes.' if result.size is not None else '')
        except (ValueError, OSError, RuntimeError):
            return 'Filesystem request rejected, Sir. Check syntax and authorized folders.'
