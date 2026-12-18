"""Synthetic local benchmark: no real user memories are accessed."""
from pathlib import Path
from statistics import median, mean
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from aurix.memory import MemoryStore

def benchmark(name, operation, count):
    timings = []
    for index in range(count):
        start = perf_counter_ns()
        operation(index)
        timings.append((perf_counter_ns() - start) / 1e6)
    timings.sort()
    print(f"{name}: count={count} mean={mean(timings):.4f} ms "
          f"median={median(timings):.4f} ms P95={timings[int(.95*(count-1))]:.4f} ms "
          f"max={max(timings):.4f} ms")

def main():
    with TemporaryDirectory(prefix="AURIX-memory-benchmark-", dir=Path.home()) as temp:
        store = MemoryStore(Path(temp) / "memory.db")
        benchmark("Insert (durable transaction)", lambda i: store.create(f"record-{i}", "Synthetic benchmark data"), 200)
        benchmark("Exact retrieval", lambda i: store.get(f"record-{i % 200}"), 1000)
        benchmark("List up to 50 records", lambda _: store.list_records(limit=50), 200)
        benchmark("Update", lambda i: store.update(f"record-{i}", "Updated synthetic data", expected_revision=1), 200)
        benchmark("Delete", lambda i: store.delete(f"record-{i}", expected_revision=2), 200)
        assert not store.list_records()
        print("Benchmark completed: all synthetic records removed.")

if __name__ == "__main__":
    main()
