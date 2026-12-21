"""Run the real local provider and print measured latency and output."""
import sys

from aurix.generative import OllamaProvider


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    provider = OllamaProvider()
    for lang, prompt in (
        ("en", "Explain recursion in two sentences."),
        ("hinglish", "Recursion kya hota hai?"),
        ("hi", "Explain machine learning simply."),
        ("hinglish", "Aaj target complete nahi hua. Help me review my approach."),
        ("en", "How many hours did I study yesterday?"),
    ):
        result = provider.generate(prompt, language=lang)
        print(f"\nLanguage: {lang}\nPrompt: {prompt}")
        print("Status:", result.status)
        print("Response:", result.text or result.reason)
        print(f"Total: {result.latency_seconds:.3f} s")
        print("First visible content:", result.first_token_seconds)
        print(f"Throughput: {result.tokens_per_second:.2f} tokens/s")
        print("Stop:", result.stop_reason)


if __name__ == "__main__":
    main()
