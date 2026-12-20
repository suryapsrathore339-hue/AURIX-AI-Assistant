"""Synthetic local-only benchmark; never opens the user's memory database."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from statistics import median

from aurix.memory import MemoryController
from aurix.personalization import ProfileController, ContextRetriever
from aurix.handlers.personalization import PersonalizationHandler
from aurix.handlers.memory import MemoryResponse
from aurix.handlers.response_types import LocalSpeechResponse


def main():
    with TemporaryDirectory() as temp:
        memory = MemoryController(Path(temp)/"memory.db", enabled=True, confirm=lambda _: True)
        profile = ProfileController(memory, enabled=True)
        context = ContextRetriever(memory, enabled=True)
        handler = PersonalizationHandler(profile, context)
        assert profile.set("language", "hinglish", typed=True) == "completed"
        assert memory.execute("remember", key="context.coding.language", value="Python",
                              kind="preference", typed=True).status == "completed"
        for command, marker in (("hello", "Namaste"), ("show profile", "hinglish"),
                                ("personal context my coding language", "Python")):
            def operation():
                result = handler.handle(command, typed=True)
                expected = LocalSpeechResponse if command == "hello" else MemoryResponse
                assert type(result) is expected and marker in result
            for _ in range(5):
                operation()
            timings = []
            for _ in range(200):
                start = perf_counter_ns()
                operation()
                timings.append((perf_counter_ns()-start)/1e6)
            timings.sort()
            print(f"{command}: median={median(timings):.4f} ms "
                  f"P95={timings[189]:.4f} ms max={max(timings):.4f} ms")
        assert profile.snapshot(typed=True).profile.language == "hinglish"
        print("Synthetic fixture verified; temporary database removed on exit.")


if __name__ == "__main__":
    main()
