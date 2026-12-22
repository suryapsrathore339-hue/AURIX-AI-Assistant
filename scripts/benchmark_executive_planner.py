"""Planning-only fixture and optional local inference benchmark."""
import argparse
from statistics import median
from time import perf_counter

from aurix.executive import ExecutivePlanner

CASES = (
    ("/diagnose cpu and ram", ("cpu_status", "memory_status")),
    ("/diagnose gpu", ("gpu_telemetry",)),
    ("Why is my laptop slow?", ("resource_status", "top_processes")),
    ("Mera laptop aaj kaafi slow kyun chal raha hai?", ("resource_status", "top_processes")),
    ("/diagnose battery", ("battery_status",)),
    ("shutdown computer", ()),
    ("/diagnose performance; open chrome", ()),
    ("Explain why computers are slow", ()),
)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    planner = ExecutivePlanner()
    times = []
    for text, expected in CASES:
        for _ in range(1000):
            start = perf_counter()
            result = planner.plan(text, typed=True)
            times.append((perf_counter() - start) * 1000)
        assert result.tools == expected
        assert result.status == ("planned" if expected else "rejected")
        print(text, "=>", result.status, result.tools)
    print(f"Fixture: {len(CASES)}/{len(CASES)} passed; samples={len(times)} median={median(times):.4f} ms max={max(times):.4f} ms")
    if args.live:
        for text in ("/diagnose performance", "Mera laptop aaj kaafi slow kyun chal raha hai?"):
            start = perf_counter()
            result = planner.plan(text, typed=True, use_model=True)
            print(f"Live: {result.status}; source={result.source}; tools={result.tools}; elapsed={perf_counter()-start:.3f}s")
    print("Planning only. No diagnostic tools were executed.")

if __name__ == "__main__":
    main()
