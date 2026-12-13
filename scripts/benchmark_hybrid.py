from statistics import median, quantiles
from time import perf_counter
from aurix.core.assistant import Aurix


def main():
    a = Aurix()
    router = a.intelligence
    router.record_execution(router.route("battery"), succeeded=True)
    cases = [("exact", "battery"), ("context", "check it again"), ("guard", "delete it"), ("ml", "how much RAM is available")]
    for label, text in cases:
        options = dict(context_enabled=True, ml_enabled=True)
        start = perf_counter()
        result = router.route(text, **options)
        cold = (perf_counter()-start)*1000
        samples = []
        for _ in range(500):
            start = perf_counter()
            router.route(text, **options)
            samples.append((perf_counter()-start)*1000)
        p95 = quantiles(samples, n=100, method="inclusive")[94]
        print(f"{label}: source={result.source.value}, reason={result.reason}, first={cold:.3f}ms, median={median(samples):.3f}ms, p95={p95:.3f}ms")
    print("Routing only; excludes hardware execution, speech and TTS.")

if __name__ == "__main__":
    main()
