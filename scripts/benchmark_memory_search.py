"""Benchmark 100k synthetic rows. Bulk fixture uses one transaction,
not the user-facing CRUD API; its time is not per-record durable latency."""
from pathlib import Path
import sqlite3
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
from aurix.memory import MemoryStore

COUNT = 100_000
def main():
    with TemporaryDirectory(prefix="AURIX-memory-search-", dir=Path.home()) as temp:
        path = Path(temp)/"memory.db"
        store = MemoryStore(path)
        if not store.keyword_search_available:
            print("FTS5 unavailable; benchmark skipped.")
            return
        start = perf_counter()
        with store._connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            conn.executemany(
                "INSERT INTO memory_records(key,value,kind,created_at,updated_at,revision) VALUES(?,?,?,?,?,?)",
                ((f"record-{i:06d}", "Synthetic programming note" + (" raremarker" if i%1000==0 else ""),
                  "fact" if i%2==0 else "preference", "synthetic", "synthetic", 1) for i in range(COUNT))
            )
            conn.execute("INSERT INTO memory_fts(memory_fts) VALUES('rebuild')")
        print("Records:",COUNT,"fixture build seconds:",round(perf_counter()-start,3))
        print("Database MiB:",round(path.stat().st_size/1048576,3))
        def bench(name, operation, n=30):
            times=[]
            for _ in range(n):
                start=perf_counter()
                result=operation()
                times.append((perf_counter()-start)*1000)
            times.sort()
            print(f"{name}: median={median(times):.4f} ms P95={times[int(.95*(n-1))]:.4f} ms max={max(times):.4f} ms")
            return result
        assert store.get("record-050000").value.endswith("raremarker")
        bench("Exact key",lambda:store.get("record-050000"))
        assert len(bench("Key prefix",lambda:store.search_prefix("record-050",limit=10)))==10
        rare=bench("FTS5 selective (100 matches)",lambda:store.search("raremarker", limit=10))
        def scan():
            with store._connection() as conn:
                # Sort after evaluating all matching rows, for the same
                # deterministic tie order as the equal-length FTS fixture.
                return conn.execute(
                    "SELECT key FROM memory_records NOT INDEXED WHERE value LIKE ? ORDER BY key LIMIT ?",
                    ("%raremarker%",10)
                ).fetchall()
        baseline=bench("Unindexed substring scan (selective)",scan)
        assert [r.key for r in rare]==[r[0] for r in baseline]
        assert len(bench("FTS5 broad (100000 matches)",lambda:store.search("programming",limit=10),10))==10
        print("Selective ranking/tie-order verification: PASS")
        print("Benchmark completed; temporary database will be removed.")
if __name__=="__main__":
    main()
