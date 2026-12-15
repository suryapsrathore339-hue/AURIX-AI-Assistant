from pathlib import Path
from tempfile import TemporaryDirectory
from statistics import median
from time import perf_counter
from aurix.automation.filesystem import RootPolicy, PathResolver, FileSearch, SearchQuery, FileOperations
from aurix.automation.filesystem.search_baseline import FileSearch as Baseline, SearchQuery as OldQuery

def main():
    with TemporaryDirectory(prefix='AURIX-compare-',dir=Path.home()) as temp:
        root=Path(temp)
        for i in range(20):
            folder=root/f'group{i}'; folder.mkdir()
            for j in range(250):
                (folder/f'file{j}.{"pdf" if j%25==0 else "txt"}').write_bytes(b'synthetic')
        resolver=PathResolver(RootPolicy({'demo':root}))
        old,new=Baseline(resolver),FileSearch(resolver)
        for label,kwargs in [('PDF',{'extension':'.pdf'}),('All',{'order':'recent'}),('Name',{'name':'file25'})]:
            times=[[],[]]
            for i in range(4):
                results={}
                for index in ([0,1] if i%2==0 else [1,0]):
                    engine,query=(old,OldQuery(**kwargs)) if index==0 else (new,SearchQuery(**kwargs))
                    start=perf_counter(); result=engine.search('demo',query); elapsed=(perf_counter()-start)*1000
                    if i: times[index].append(elapsed)
                    results[index]=result
                assert results[0].complete and results[1].complete
                assert [m.relative for m in results[0].matches]==[m.relative for m in results[1].matches]
            a,b=map(median,times)
            print(f'{label}: baseline={a:.3f} ms optimized={b:.3f} ms ratio={a/b:.2f}x ranking=PASS')
        ops=FileOperations(resolver,confirm=lambda _:True)
        for operation in ('info','mkdir'):
            times=[]
            for i in range(100):
                result=ops.execute(operation,'demo','group0/file0.pdf' if operation=='info' else f'bench{i}')
                assert result.status=='completed'; times.append(result.elapsed_ms)
            print(f'{operation}: median={median(times):.4f} ms')
if __name__=='__main__': main()
