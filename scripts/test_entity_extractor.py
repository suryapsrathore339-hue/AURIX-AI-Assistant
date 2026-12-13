
from aurix.intelligence.entities import EntityExtractor


extractor = EntityExtractor()

samples = [
    "Open Google Chrome",
    "Open VS Code",
    "Chrome aur Notepad kholo",
    "क्रोम खोलो",
    "Check my CPU and RAM",
    "Meri battery kitni hai",
    "मेरी बैटरी कितनी है",
    "Set volume to 50%",
    "Set brightness to 75 percent",
    "Wait for 2 minutes",
    "Wait for 1.5 hours",
    "5 मिनट रुको",
    "Find report.pdf",
    'Open "Project Report.pdf"',
    "Find chrome.py",
    "Close it",
    "Check it again",
    "इसे दोबारा खोलो",
    "Battery battery battery",
    "Set volume to 150%",
    "Set volume to -20%",
    "Wait for 0 seconds",
    "Wait for 100 hours",
    "What is the capital of India?",
    "",
]


def main():
    for index, text in enumerate(samples, start=1):

        entities = extractor.extract(text)

        print(f"\n[{index:02d}] {text!r}")

        if not entities:
            print("     No entities detected")
            continue

        for entity in entities:
            print(
                f"     {entity.type.value:<18}"
                f" | {str(entity.value):<20}"
                f" | {entity.text}"
            )

    print("\nEntity extraction demonstration completed.")


if __name__ == "__main__":
    main()
