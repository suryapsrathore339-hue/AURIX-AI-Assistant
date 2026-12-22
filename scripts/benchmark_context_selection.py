"""Synthetic context selection benchmark; optional live local model probe."""
import argparse
from statistics import median
from time import perf_counter
import sys

from aurix.generative.relevance import select_relevant
from aurix.generative.working_memory import Turn, select_recent, turn_size

B = Turn("Explain binary search", "Halve a sorted range to find a target.")
G = Turn("Explain gradient descent", "Update parameters using the learning rate.")
R = Turn("Explain recursion", "A function calls itself until a base case.")
D = Turn("Explain databases", "A relational database stores structured rows.")
H = Turn("रिकर्शन क्या है?", "फलन स्वयं को बुलाता है।")

CASES = [
    ("reference", "What is its learning rate?", (B,R,G), (G,), "en"),
    ("old_topic", "What about binary search complexity?", (B,R,G), (B,), "en"),
    ("new_topic", "Explain photosynthesis", (B,R,G), (), "en"),
    ("translation", "Hinglish mein samjhao.", (B,R,G), (G,), "hinglish"),
    ("example", "Give an example.", (B,G,R), (R,), "en"),
    ("hindi", "रिकर्शन का उदाहरण बताओ", (D,H,G), (H,), "hi"),
    ("explicit", "Explain databases", (D,G,R), (D,), "en"),
    ("empty", "What is recursion?", (), (), "en"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Also call local LLM for selected contexts")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    totals = {}
    for label, method in [
        ("recent", lambda query, history: select_recent(history)),
        ("relevant", select_relevant),
    ]:
        exact = extra = omitted = byte_count = 0
        times = []
        for _, query, history, expected, _ in CASES:
            result = method(query, history)
            exact += result == expected
            extra += len(set(result) - set(expected))
            omitted += len(set(expected) - set(result))
            byte_count += sum(map(turn_size, result))
            for _ in range(1000):
                start = perf_counter()
                method(query, history)
                times.append((perf_counter() - start) * 1000)
        totals[label] = byte_count
        print(f"{label}: exact={exact}/{len(CASES)} extra={extra} omitted={omitted} "
              f"history_bytes={byte_count} median_ms={median(times):.4f}")
    if totals["recent"]:
        print(f"History byte reduction on fixture: {(1-totals['relevant']/totals['recent'])*100:.2f}%")
    print("Synthetic selection correctness only; not an answer quality metric.")
    if args.live:
        from aurix.generative import OllamaProvider
        model = OllamaProvider()
        for name, question, history, _, language in CASES[:4]:
            selected = select_relevant(question, history)
            result = model.generate(question, language=language, history=selected)
            print(f"\n{name} | selected={len(selected)} | {result.status} | {result.latency_seconds:.3f}s")
            print(question)
            print(result.text or result.reason)


if __name__ == "__main__":
    main()
