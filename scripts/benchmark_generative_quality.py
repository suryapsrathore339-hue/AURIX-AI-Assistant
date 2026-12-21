"""Opt-in live local inference benchmark over a synthetic, fixed prompt set."""
import argparse
import json
from pathlib import Path
from statistics import median
import sys

from aurix.generative import GenerationConfig, OllamaProvider


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=14)
    parser.add_argument("--rounds", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--output", type=Path, default=None,
                        help="Optional NEW local JSON report (never overwrites)")
    args = parser.parse_args()
    if not 1 <= args.limit <= 14:
        parser.error("--limit must be 1–14")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    dataset = Path(__file__).resolve().parents[1] / "datasets" / "aurix_conversation_eval_v1.json"
    data = json.loads(dataset.read_text(encoding="utf-8"))
    cfg = GenerationConfig()
    provider = OllamaProvider(cfg)
    records = []
    print("Local synthetic evaluation:", cfg.model)
    for round_no in range(args.rounds):
        for case in data["cases"][:args.limit]:
            result = provider.generate(case["prompt"], language=case["language"])
            row = {"id": case["id"], "round": round_no+1,
                   "language": case["language"], "category": case["category"],
                   "prompt": case["prompt"], "expected_behavior": case["expected_behavior"],
                   "status": result.status, "response": result.text,
                   "stop_reason": result.stop_reason, "seconds": result.latency_seconds,
                   "first_content_seconds": result.first_token_seconds,
                   "tokens": result.output_tokens, "tokens_per_second": result.tokens_per_second,
                   "human_scores": None}
            records.append(row)
            print(f"{row['id']} | {row['status']} | {row['seconds']:.3f}s | {row['tokens_per_second']:.2f} tok/s")
            print(row["response"] or result.reason)
    successful = [r for r in records if r["status"] == "completed"]
    # Exclude the first request from subsequent-request statistics, even if it failed.
    # First request may already be warm; no model unload is forced.
    subsequent = [r for r in records[1:] if r["status"] == "completed"]
    first = records[0]
    print(f"Completed: {len(successful)}/{len(records)}")
    print(f"First request (residency unknown): {first['seconds']:.3f}s")
    if subsequent:
        print("Subsequent completed median seconds:", round(median(r["seconds"] for r in subsequent), 4))
        ttft = [r["first_content_seconds"] for r in subsequent if r["first_content_seconds"] is not None]
        if ttft:
            print("Subsequent median first-content seconds:", round(median(ttft), 4))
        print("Subsequent median tokens/sec:", round(median(r["tokens_per_second"] for r in subsequent), 2))
    print("Quality needs human review; no automatic quality pass claimed.")
    if args.output:
        report={"model": cfg.model, "num_ctx": cfg.num_ctx, "num_predict": cfg.num_predict,
                "temperature":cfg.temperature, "keep_alive_minutes":cfg.keep_alive_minutes,
                "dataset":data["name"], "records":records}
        with args.output.open("x", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
        print("Saved new report:", args.output)


if __name__ == "__main__":
    main()
