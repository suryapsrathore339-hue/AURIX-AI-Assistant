
"""Evaluate the deterministic AURIX linguistic guard."""

from aurix.intelligence.guard import inspect_command


TEST_CASES = [
    # Supported commands
    ("check battery status", True),
    ("show CPU usage", True),
    ("battery ka status batao", True),
    ("बैटरी की स्थिति बताओ", True),
    ("RAM kitni free hai", True),
    ("available storage", True),
    ("what is your name", True),
    ("hello AURIX", True),
    ("मदद करो", True),
    ("check batery statuss", True),

    # Observed validation false acceptances
    ("check CPU and RAM together", False),
    ("my battery is damaged", False),
    ("CPU aur RAM dono check karo", False),
    ("show battery and storage", False),

    # Additional negative cases
    ("do not check battery status", False),
    ("battery mat batao", False),
    ("बैटरी मत बताओ", False),
    ("delete my files", False),
    ("restart the computer", False),
    ("browser kholo", False),
    ("explain the concept of memory", False),
    ("CPU ka concept samjhao", False),
    ("बैटरी पर लेख लिखो", False),
    ("meri battery kharab hai", False),
    ("सीपीयू और रैम की जांच करो", False),
    ("", False),
    ("   ", False),
]


def main():

    passed = 0

    print("=" * 65)
    print("AURIX LINGUISTIC GUARD TEST")
    print("=" * 65)

    for text, expected in TEST_CASES:

        result = inspect_command(text)

        correct = result.allowed == expected

        if correct:
            passed += 1

        status = "PASS" if correct else "FAIL"

        print(f"\n[{status}] {text!r}")
        print(f"Expected allowed: {expected}")
        print(f"Actual allowed: {result.allowed}")
        print(f"Reason: {result.reason}")

    total = len(TEST_CASES)

    print("\n" + "=" * 65)
    print(f"Passed: {passed}/{total}")
    print(f"Accuracy: {passed / total * 100:.2f}%")
    print("=" * 65)

    assert passed == total, "Guard test failures detected."


if __name__ == "__main__":
    main()
