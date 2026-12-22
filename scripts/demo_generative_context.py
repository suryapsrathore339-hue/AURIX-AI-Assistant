"""Live local working-memory probe using synthetic conversational turns."""
import sys
from aurix.generative import OllamaProvider
from aurix.generative.working_memory import WorkingMemory, Turn, select_recent


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    model = OllamaProvider()
    memory = WorkingMemory()
    for question, language in [
        ("Explain binary search in two sentences.", "en"),
        ("What is its time complexity?", "en"),
        ("Give me a short example using a sorted list.", "en"),
        ("Hinglish mein samjhao.", "hinglish"),
    ]:
        history, rev = memory.snapshot()
        chosen = select_recent(history)
        result = model.generate(question, language=language, history=chosen)
        print(f"\nQuestion: {question}")
        print(f"Context pairs: {len(chosen)} | Status: {result.status} | "
              f"Total: {result.latency_seconds:.3f}s | Tokens/sec: {result.tokens_per_second:.2f}")
        print(result.text or result.reason)
        if result.status == "completed":
            print("Recorded:", memory.append(Turn(question, result.text), expected_revision=rev))
        else:
            print("Not recorded; stopping probe.")
            break
    print("\nStored pairs and bytes:", memory.status())
    memory.clear()
    print("After clear:", memory.status())


if __name__ == "__main__":
    main()
