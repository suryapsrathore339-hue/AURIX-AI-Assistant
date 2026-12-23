"""Unicode-safe, synthetic demo. Optional local-only Ollama inference."""
import argparse
import sys
from time import perf_counter
from aurix.affect import infer_affect
from aurix.affect.advisory import communication_hint
from aurix.generative.conversation import select_language, eligible_query

SAMPLES = (
    "I am happy with my progress.",
    "Yaar, aaj mera target complete nahi hua.",
    "Mujhe samajh nahi aa raha ye algorithm.",
    "मुझे चिंता हो रही है।",
    "मैं बहुत खुश हूँ।",
    "Great, another error.",
    "I am happy but I am worried.",
    "I am angry; shutdown computer",
    "Show CPU usage.",
)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="Use local Ollama for eligible synthetic prompts")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    provider = None
    if args.live:
        from aurix.generative import OllamaProvider
        provider = OllamaProvider()
    for text in SAMPLES:
        start = perf_counter()
        result = infer_affect(text)
        hint = communication_hint(text)
        language = select_language(text)
        eligible = eligible_query(text, "unrecognized_request")
        elapsed = (perf_counter() - start) * 1000
        print("\nInput:", text)
        # ASCII escape verifies codepoints if the console font cannot render Hindi.
        if language == "hi":
            print("Unicode verification:", text.encode("unicode_escape").decode("ascii"))
        print(f"Signal: {result.emotion}; evidence: {result.evidence}; language: {language}; advisory eligible: {eligible}")
        print("Hint:", hint or "(none)")
        print(f"Policy latency: {elapsed:.4f} ms")
        if provider is not None and eligible:
            answer = provider.generate(text, language=language)
            print("Status:", answer.status)
            print("Response:", answer.text or answer.reason)
            print(f"Total: {answer.latency_seconds:.3f}s")
    if provider is not None:
        from aurix.generative.conversation import GenerativeConversation
        from aurix.handlers.response_types import GeneratedResponse
        session = GenerativeConversation(provider, context_enabled=True)
        print("\n=== Temporary context demo (synthetic) ===")
        try:
            for text in ("I missed my target. I planned five tasks and finished two.",
                         "I feel disappointed about that target. How should I review my approach?"):
                answer = session.answer(text)
                print("Input:", text)
                print("Generated:", isinstance(answer, GeneratedResponse))
                print("Response:", answer)
            print(session.status())
        finally:
            session.clear()
            print("Temporary context cleared.")
    print("\nSynthetic demonstration only; no operating-system action or persistent emotion storage.")

if __name__ == "__main__":
    main()
