"""Fixture agreement and warm CPU-only inference timing; not a quality benchmark."""
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import median
from time import perf_counter_ns

from aurix.affect import infer_affect

def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    path = Path(__file__).resolve().parents[1] / "datasets/aurix_affect/phase2_seed.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    totals, correct = Counter(), Counter()
    for row in rows:
        result = infer_affect(row["text"])
        lang = row["language"]
        totals[lang] += 1
        if (result.emotion, result.evidence, result.possible_sarcasm) == (
            row["expected"], row["evidence"], row.get("possible_sarcasm", False)):
            correct[lang] += 1
        else:
            print("MISMATCH:", row["id"], result)
    for lang in sorted(totals):
        print(f"{lang}: {correct[lang]}/{totals[lang]}")
    for row in rows:
        infer_affect(row["text"])
    samples = []
    for index in range(10000):
        text = rows[index % len(rows)]["text"]
        start = perf_counter_ns()
        infer_affect(text)
        samples.append((perf_counter_ns() - start) / 1e6)
    samples.sort()
    print(f"Fixture: {sum(correct.values())}/{len(rows)}; samples={len(samples)} "
          f"median_ms={median(samples):.4f} p95_ms={samples[9499]:.4f} max_ms={samples[-1]:.4f}")
    print("Seed cases are AI-assisted synthetic regression fixtures, not a held-out dataset.")
    print("No LLM, operating-system action, or persistent memory was used.")
    return int(sum(correct.values()) != len(rows))

if __name__ == "__main__":
    raise SystemExit(main())
