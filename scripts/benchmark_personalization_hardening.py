"""Compare existing batch reads with sequential reads, using synthetic data."""
from pathlib import Path
from tempfile import TemporaryDirectory
from statistics import median
from time import perf_counter_ns
from aurix.memory import MemoryController
from aurix.personalization import ProfileController, ContextRetriever, plan_context
from aurix.handlers.personalization import PersonalizationHandler


def timed(fn, samples=200):
    for _ in range(5):
        fn()
    samples_ms=[]
    for _ in range(samples):
        start=perf_counter_ns()
        fn()
        samples_ms.append((perf_counter_ns()-start)/1e6)
    samples_ms.sort()
    return median(samples_ms),samples_ms[(95*len(samples_ms)+99)//100-1],max(samples_ms)


def compare(a,b):
    for _ in range(5):
        assert a()==b()
    samples=[[],[]]
    for i in range(100):
        order=(0,1) if i%2==0 else (1,0)
        results=[None,None]
        for j in order:
            start=perf_counter_ns()
            results[j]=(a,b)[j]()
            samples[j].append((perf_counter_ns()-start)/1e6)
        assert results[0]==results[1]
    return tuple(median(s) for s in samples)


def main():
    with TemporaryDirectory() as temp:
        memory=MemoryController(Path(temp)/"memory.db",enabled=True,confirm=lambda _:True)
        profile=ProfileController(memory,enabled=True)
        prefs={"address":"contextual","language":"hinglish","tone":"friendly","humor":"adaptive",
               "detail":"adaptive","proactive":"contextual","relationship":"executive","correction":"constructive"}
        for field,value in prefs.items():
            assert profile.set(field,value,typed=True)=="completed"
        for field,value in (("goal","Learn programming"),("language","Python"),("editor","Code editor")):
            assert memory.execute("remember",key="context.coding."+field,value=value,kind="preference",typed=True).status=="completed"
        context=ContextRetriever(memory,enabled=True)
        handler=PersonalizationHandler(profile,context)
        for label,keys in (("Profile (8 keys)",tuple("profile."+f for f in prefs)),
                           ("Context (3 keys)",plan_context("my coding goal language editor").keys)):
            def sequential():
                records=[]
                for key in keys:
                    r=memory.execute("recall",key=key,typed=True)
                    assert r.status=="completed"
                    records.extend(r.records)
                return tuple(sorted(records,key=lambda r:r.key))
            def batch():
                r=memory.recall_many(keys,typed=True)
                assert r.status=="completed"
                return tuple(sorted(r.records,key=lambda r:r.key))
            s,b=compare(sequential,batch)
            print(f"{label}: sequential={s:.4f} ms batch={b:.4f} ms ratio={s/b:.2f}x equivalence=PASS")
        for label,operation in (("Context planning",lambda:plan_context("my coding goal language editor")),
                                ("Context retrieval",lambda:context.retrieve("my coding goal language editor",typed=True)),
                                ("Personalized greeting",lambda:handler.handle("hello",typed=True))):
            m,p95,mx=timed(operation)
            print(f"{label}: median={m:.4f} ms P95={p95:.4f} ms max={mx:.4f} ms")
        assert profile.snapshot(typed=True).profile.language=="hinglish"
        assert context.retrieve("my coding without using memory",typed=True).status=="suppressed"
        print("Synthetic fixture verified; no production database accessed.")


if __name__=="__main__":
    main()
