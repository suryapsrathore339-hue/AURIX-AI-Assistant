"""Bounded context lookup benchmark using an isolated synthetic database."""
from pathlib import Path
from tempfile import TemporaryDirectory
from statistics import median
from time import perf_counter_ns
from aurix.memory import MemoryController, MemoryStore
from aurix.personalization import ContextRetriever, plan_context


def main():
    with TemporaryDirectory(prefix="AURIX-context-",dir=Path.home()) as tmp:
        path=Path(tmp)/"memory.db"
        store=MemoryStore(path)
        with store._connection() as conn:
            conn.executemany(
                "INSERT INTO memory_records(key,value,kind,created_at,updated_at,revision) VALUES(?,?,?,?,?,?)",
                ((f"unrelated-{i:06d}","Synthetic note","fact","synthetic","synthetic",1) for i in range(10000))
            )
            if conn.execute("SELECT 1 FROM sqlite_master WHERE name='memory_fts'").fetchone():
                conn.execute("INSERT INTO memory_fts(memory_fts) VALUES('rebuild')")
        memory=MemoryController(path,enabled=True,confirm=lambda _:True)
        retriever=ContextRetriever(memory,enabled=True)
        query="my coding goal language editor"
        plan=plan_context(query)
        for key,value in zip(plan.keys,("Learn programming","Python","VS Code")):
            assert memory.execute("remember",key=key,value=value,kind="preference",typed=True).status=="completed"
        expected=tuple(zip(plan.keys,("Learn programming","Python","VS Code")))
        def baseline():
            return tuple((key,memory.execute("recall",key=key,typed=True).records[0].value) for key in plan.keys)
        def batch():
            result=retriever.retrieve(query,typed=True)
            assert result.status=="completed"
            return tuple((row.key,row.value) for row in result.items)
        operations=(("Sequential exact keys",baseline,expected),("Context retrieval",batch,expected),
                    ("Context planning",lambda:plan_context(query),plan),
                    ("Ambiguous abstention",lambda:retriever.retrieve("my coding and study",typed=True).status,"ambiguous"))
        times={name:[] for name,_,_ in operations}
        for _ in range(5):
            for _,op,wanted in operations:
                assert op()==wanted
        for i in range(200):
            for name,op,wanted in operations[i%4:]+operations[:i%4]:
                start=perf_counter_ns()
                result=op()
                times[name].append((perf_counter_ns()-start)/1e6)
                assert result==wanted
        print("Synthetic records: 10003; requested context fields: 3")
        for name,samples in times.items():
            samples.sort()
            print(f"{name}: median={median(samples):.4f} ms P95={samples[189]:.4f} ms max={max(samples):.4f} ms")
        print(f"Context pipeline speedup over sequential lookup: {median(times['Sequential exact keys'])/median(times['Context retrieval']):.2f}x")
        print("Exact result equivalence and abstention: PASS. Synthetic database removed on exit.")


if __name__=="__main__":
    main()
