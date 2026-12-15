from pathlib import Path
from tempfile import TemporaryDirectory

from aurix.automation.filesystem import (
    RootPolicy,
    PathResolver,
    FileOperations,
)


def confirm(prompt):
    print(f"\nConfirmation: {prompt}")

    try:
        return input("Type YES to authorize: ") == "YES"
    except (EOFError, KeyboardInterrupt):
        return False


with TemporaryDirectory(
    prefix="AURIX-demo-",
    dir=Path.home(),
) as temp:

    root = Path(temp)

    (root / "report.txt").write_text(
        "AURIX filesystem demonstration",
        encoding="utf-8",
    )

    resolver = PathResolver(
        RootPolicy({"demo": root})
    )

    operations = FileOperations(
        resolver,
        confirm=confirm,
    )

    cases = [
        ("info", "report.txt", None, "completed"),
        ("mkdir", "Projects", None, "completed"),
        ("copy", "report.txt", "Projects/copy.txt", "completed"),
        ("rename", "Projects/copy.txt", "Projects/final.txt", "completed"),
        ("move", "Projects/final.txt", "final.txt", "completed"),
        ("copy", "final.txt", "report.txt", "conflict"),
        ("info", "../outside.txt", None, "rejected"),
        ("delete", "report.txt", None, "rejected"),
    ]

    passed = 0

    print("=" * 60)
    print("AURIX FILE OPERATIONS DEMONSTRATION")
    print("=" * 60)

    for operation, source, destination, expected in cases:

        result = operations.execute(
            operation,
            "demo",
            source,
            destination,
        )

        success = result.status == expected
        passed += int(success)

        print(f"\nOperation : {operation}")
        print(f"Status    : {result.status}")
        print(f"Expected  : {expected}")
        print(f"Reason    : {result.reason}")
        print(f"Latency   : {result.elapsed_ms:.4f} ms")
        print(f"Test      : {'PASS' if success else 'FAIL'}")

        if result.size is not None:
            print(f"Size      : {result.size} bytes")

    print("\nFINAL DIRECTORY CONTENTS")

    for path in sorted(root.rglob("*")):
        print(path.relative_to(root))

    original = root / "report.txt"
    final = root / "final.txt"

    integrity = (
        original.exists()
        and final.exists()
        and original.read_bytes() == final.read_bytes()
    )

    print(f"\nContent integrity: {'PASS' if integrity else 'FAIL'}")
    print(f"Operations passed: {passed}/{len(cases)}")

    assert passed == len(cases)
    assert integrity

print("\nDEMONSTRATION COMPLETED")
