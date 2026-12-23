"""Synthetic live quality review with explicit local Ollama opt-in."""
import argparse
import sys
from time import perf_counter
from aurix.generative.conversation import GenerativeConversation
from aurix.generative.prompt import build_messages
from aurix.generative.refinement import parse_progress, normalize_address
from aurix.handlers.response_types import GeneratedResponse

CASES = (
    ("I am happy with my progress.", "en"),
    ("Yaar, aaj mera target complete nahi hua.", "hinglish"),
    ("Mujhe samajh nahi aa raha ye algorithm.", "hinglish"),
    ("मुझे चिंता हो रही है।", "hi"),
    ("मैं बहुत खुश हूँ।", "hi"),
    ("Great, another error.", "en"),
    ("I missed my target. I planned five tasks and finished two.", "en"),
)
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    print("Arithmetic:", parse_progress(CASES[-1][0]))
    print("Address:", normalize_address("Sir Rathore, nice work.", "en"))
    if not args.live:
        for text, lang in CASES:
            system = build_messages(text, lang)[0]["content"]
            print(text, "| system bytes:", len(system.encode("utf-8")))
        return
    session = GenerativeConversation(context_enabled=True)
    try:
        for index, (text, lang) in enumerate(CASES):
            session.clear()
            start = perf_counter()
            answer = session.answer(text)
            print("\nInput:", text)
            print("Generated:", isinstance(answer, GeneratedResponse))
            print("AURIX:", answer)
            print(f"Latency: {perf_counter()-start:.3f}s")
        start = perf_counter()
        answer = session.answer("I feel disappointed about that target. How should I review my approach?")
        print("\nFollow-up:", answer)
        print(f"Latency: {perf_counter()-start:.3f}s")
    finally:
        session.clear()
    print("\nReview: factual correctness, natural language, appropriate tone, optional address, no invented circumstances, no unnecessary follow-up.")
if __name__ == "__main__":
    main()
