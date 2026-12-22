"""Real local read-only diagnostics; no model calls by default."""
import argparse
from statistics import median
from time import perf_counter

from aurix.executive.controller import ExecutiveController

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live-model", action="store_true", help="Opt in to local plan selection for performance")
    args = parser.parse_args()
    controller = ExecutiveController()
    for request in ("/diagnose cpu and ram", "/diagnose battery", "/diagnose gpu",
                    "/diagnose performance", "Mera laptop aaj kaafi slow kyun chal raha hai?"):
        timings = []
        for _ in range(5):
            start = perf_counter()
            result = controller.diagnose(request, typed=True, use_model=args.live_model)
            timings.append((perf_counter() - start) * 1000)
        print(f"\n{request} | {result.status} | {result.source} | median={median(timings):.2f}ms max={max(timings):.2f}ms")
        print(result.text)
        print("Providers:", [(o.tool,o.status,o.provider) for o in result.execution.observations])
    print("\nRead-only checks finished. No settings changed.")

if __name__ == "__main__":
    main()
