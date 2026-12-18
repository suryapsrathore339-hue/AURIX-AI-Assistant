"""Compare exact FTS ranking strategies on synthetic data; never touches user memory."""
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
from aurix.memory import MemoryStore
from aurix.memory.search import keyword_expression

COUNT = 100_000
COLUMNS = "m.key,m.value,m.kind,m.created_at,m.updated_at,m.revision,m.generation"
BASE = (" FROM memory_fts JOIN memory_records AS m ON m.rowid=memory_fts.rowid "
        "WHERE memory_fts MATCH ?")


def main():
    with TemporaryDirectory(prefix="AURIX-memory-audit-", dir=Path.home()) as temp:
        store = MemoryStore(Path(temp) / "memory.db")
        if not store.keyword_search_available:
            print("FTS5 unavailable; comparison skipped.")
            return
        with store._connection() as conn:
            conn.executemany(
                "INSERT INTO memory_records(key,value,kind,created_at,updated_at,revision) VALUES(?,?,?,?,?,?)",
                ((f"record-{i:06d}", "Synthetic programming note" + (" raremarker" if i%1000==0 else ""),
                  "fact" if i%2==0 else "preference", "synthetic", "synthetic", 1)
                 for i in range(COUNT)),
            )
            conn.execute("INSERT INTO memory_fts(memory_fts) VALUES('rebuild')")
        start = perf_counter()
        assert store.verify_integrity() == "verified"
        print(f"Integrity: PASS ({(perf_counter()-start)*1000:.3f} ms)")
        print("Records:", COUNT)
        for label, query, kind in (
            ("selective", "raremarker", None),
            ("broad", "programming", None),
            ("filtered broad", "programming", "preference"),
        ):
            base = BASE + (" AND m.kind=?" if kind else "")
            params = (keyword_expression(query),) + ((kind,) if kind else ()) + (10,)
            statements = {
                "current": "SELECT " + COLUMNS + base + " ORDER BY bm25(memory_fts,3.0,1.0),m.key LIMIT ?",
                "rank": "SELECT " + COLUMNS + base + " AND rank MATCH 'bm25(3.0,1.0)' ORDER BY rank,m.key LIMIT ?",
                "two_stage": ("WITH top AS MATERIALIZED (SELECT m.id,m.key,bm25(memory_fts,3.0,1.0) AS score"
                              + base + " ORDER BY score,m.key LIMIT ?) SELECT " + COLUMNS
                              + " FROM top JOIN memory_records AS m ON m.id=top.id ORDER BY top.score,top.key"),
            }
            reference = store.search(query, kind=kind, limit=10)
            expected = [(r.key,r.value,r.kind,r.created_at,r.updated_at,r.revision,r.generation) for r in reference]
            times = {name: [] for name in statements}
            for i in range(10):
                names = list(statements)
                names = names[i%3:]+names[:i%3]
                for name in names:
                    start = perf_counter()
                    with store._connection() as conn:
                        rows = conn.execute(statements[name], params).fetchall()
                    times[name].append((perf_counter()-start)*1000)
                    assert rows == expected, f"{label}: {name} ranking mismatch"
            print(label, "ranking: PASS")
            for name, samples in times.items():
                print(f"  {name}: median={median(samples):.4f} ms max={max(samples):.4f} ms")
        print("Synthetic database removed on exit. Production search unchanged.")


if __name__ == "__main__":
    main()
