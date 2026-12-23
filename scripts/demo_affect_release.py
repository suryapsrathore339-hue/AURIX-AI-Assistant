"""Synthetic release smoke test: direct arithmetic, optionally model conversation."""
import argparse
import sys
from statistics import median
from time import perf_counter, perf_counter_ns
from aurix.generative.conversation import GenerativeConversation
from aurix.handlers.response_types import GeneratedResponse
from aurix.tts.language import prepare_local_speech

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--live",action="store_true", help="Also ask local Qwen two synthetic advisory questions")
    args=parser.parse_args()
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8",errors="backslashreplace")
    c=GenerativeConversation(context_enabled=True)
    def answer(text):
        start=perf_counter()
        result=c.answer(text)
        print("\nInput:",text)
        print("Response:", result)
        print("Source:", "model" if isinstance(result,GeneratedResponse) else "local response")
        print(f"Latency: {(perf_counter()-start)*1000:.3f} ms")
        return result
    try:
        first=answer("I missed my target. I planned five tasks and finished two.")
        assert "2 of 5 tasks (40%)" in first and "3 tasks remain" in first
        assert "3 tasks remain" in answer("How many tasks remain?")
        c.clear()
        assert "How many tasks did you plan" in answer("How many tasks remain?")
        c.clear()
        roman=answer("Maine 5 tasks plan kiye aur 2 complete kiye.")
        print("Speech text:", prepare_local_speech(str(roman),"hinglish"))
        print("Action is not executed:",answer("I am angry; shutdown computer"))
        if args.live:
            c.clear()
            answer("I missed my target. I planned five tasks and finished two.")
            answer("I feel disappointed about that target. How should I review my approach?")
            c.clear()
            answer("Mujhe samajh nahi aa raha ye algorithm.")
    finally:
        c.clear()
    fresh=GenerativeConversation()
    times=[]
    for _ in range(10000):
        start=perf_counter_ns()
        fresh.answer("I planned five tasks and finished two.")
        times.append((perf_counter_ns()-start)/1e6)
    times.sort()
    print(f"Grounded report: samples=10000 median={median(times):.4f} ms P95={times[9499]:.4f} ms max={times[-1]:.4f} ms")
    print("No system action or persistent storage used. Benchmark excludes speech/playback.")
if __name__=="__main__":
    main()
