from pathlib import Path
from tempfile import TemporaryDirectory
from statistics import median
from time import perf_counter
from aurix.automation.filesystem import RootPolicy, PathResolver, FileSearch, SearchQuery


def main():
    with TemporaryDirectory(prefix='AURIX-search-', dir=Path.home()) as temp:
        root=Path(temp)
        for i in range(20):
            folder=root/f'group{i}'
            folder.mkdir()
            for j in range(250):
                (folder/f'file{j}.{"pdf" if j%25==0 else "txt"}').write_bytes(b'synthetic')
        engine=FileSearch(PathResolver(RootPolicy({'demo':root})))
        for label,query in [('PDF filter',SearchQuery(extension='.pdf')),('All files',SearchQuery(order='recent')),('Name filter',SearchQuery(name='file25'))]:
            times=[]
            for _ in range(3):
                start=perf_counter()
                result=engine.search('demo',query)
                times.append((perf_counter()-start)*1000)
            print(f'{label}: median={median(times):.3f} ms; visited={result.visited}; candidates={result.candidates}; returned={len(result.matches)}; complete={result.complete}; reasons={result.reasons}')

if __name__=='__main__':
    main()
