"""Standalone synthetic consent demo; no personal memory is opened."""
from pathlib import Path
from tempfile import TemporaryDirectory
from aurix.memory import MemoryController

def main():
    with TemporaryDirectory(prefix="AURIX-memory-demo-", dir=Path.home()) as directory:
        path = Path(directory)/"memory.db"
        approvals = iter((True, False, True, True))
        def confirm(prompt):
            answer = next(approvals)
            print("Synthetic confirmation:", prompt, "=>", "YES" if answer else "NO")
            return answer
        controller = MemoryController(path, enabled=True, confirm=confirm)
        cases = [
            (MemoryController(path), "remember", {"key":"language","value":"Python"}, "disabled"),
            (controller, "remember", {"key":"language","value":"Python","kind":"preference"}, "completed"),
            (controller, "recall", {"key":"language"}, "completed"),
            (controller, "update", {"key":"language","value":"Rust"}, "cancelled"),
            (controller, "update", {"key":"language","value":"Rust"}, "completed"),
            (controller, "search", {"query":"Rust"}, "completed"),
            (controller, "recall", {"key":"language","spoken":True}, "rejected"),
            (controller, "remember", {"key":"password","value":"synthetic"}, "rejected"),
            (controller, "forget", {"key":"language"}, "completed"),
            (controller, "recall", {"key":"language"}, "not_found"),
        ]
        for engine, operation, kwargs, expected in cases:
            result = engine.execute(operation, typed=True, **kwargs)
            print(operation, "=>", result.status, "records:", [(row.key,row.value) for row in result.records])
            assert result.status == expected
        print(f"{len(cases)}/{len(cases)} scenarios passed. Synthetic database removed on exit.")
if __name__ == "__main__":
    main()
