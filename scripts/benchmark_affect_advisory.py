"""Warm prompt assembly with and without affect guidance; not inference timing."""
from statistics import median
from time import perf_counter_ns
from aurix.generative.prompt import build_messages

def main():
    groups = {
        "no_signal": ("Explain binary search.", "en"),
        "explicit": ("I am worried about tomorrow.", "en"),
        "situational": ("Mera target complete nahi hua.", "hinglish"),
        "mixed": ("I am happy but I am worried.", "en"),
    }
    for name, (query, lang) in groups.items():
        messages = build_messages(query, lang)
        samples = []
        for _ in range(2500):
            t = perf_counter_ns()
            build_messages(query, lang)
            samples.append((perf_counter_ns() - t) / 1e6)
        samples.sort()
        print(f"{name}: median_ms={median(samples):.4f} p95_ms={samples[2374]:.4f} "
              f"max_ms={samples[-1]:.4f} system_bytes={len(messages[0]['content'].encode('utf-8'))}")
    print("Prompt construction only. Not LLM inference, token count or human evaluation.")

if __name__ == "__main__":
    main()
