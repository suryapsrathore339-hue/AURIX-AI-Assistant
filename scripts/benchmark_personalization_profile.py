"""Compare exact-key profile reads; temporary synthetic database only."""
from pathlib import Path
from tempfile import TemporaryDirectory
from statistics import median
from time import perf_counter_ns

from aurix.memory import MemoryController
from aurix.personalization import ProfileController, OPTIONS


def main():
    with TemporaryDirectory(prefix="AURIX-profile-",dir=Path.home()) as temp:
        memory = MemoryController(Path(temp)/"memory.db",enabled=True,confirm=lambda _: True)
        controller = ProfileController(memory,enabled=True)
        settings = {"address":"contextual","language":"hinglish","tone":"friendly","humor":"adaptive","detail":"adaptive","proactive":"contextual","relationship":"executive","correction":"constructive"}
        for field,value in settings.items():
            assert controller.set(field,value,typed=True)=="completed"
        keys = tuple("profile."+field for field in OPTIONS)
        expected = {key: settings[key.removeprefix("profile.")] for key in keys}
        def sequential():
            rows = [memory.execute("recall",key=k,typed=True).records[0] for k in keys]
            return {row.key: row.value for row in rows}
        def batch():
            rows = memory.recall_many(keys,typed=True).records
            return {row.key: row.value for row in rows}
        def profile():
            result = controller.snapshot(typed=True)
            assert result.status=="completed" and len(result.stored)==len(keys)
            return {k:getattr(result.profile,k.removeprefix("profile.")) for k in keys}
        operations = [("Sequential exact-key",sequential),("Batch exact-key",batch),("Validated profile",profile)]
        timings = {name:[] for name,_ in operations}
        for _ in range(5):
            for _,operation in operations:
                assert operation()==expected
        for i in range(200):
            for name,operation in operations[i%3:]+operations[:i%3]:
                start=perf_counter_ns()
                result=operation()
                timings[name].append((perf_counter_ns()-start)/1e6)
                assert result==expected
        for name,samples in timings.items():
            samples.sort()
            print(f"{name}: median={median(samples):.4f} ms P95={samples[189]:.4f} ms max={max(samples):.4f} ms")
        print("Batch speedup:",round(median(timings["Sequential exact-key"])/median(timings["Batch exact-key"]),2),"x")
        print("Result equivalence: PASS. Synthetic database removed on exit.")


if __name__=="__main__":
    main()
