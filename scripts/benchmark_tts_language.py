from statistics import median
from time import perf_counter_ns
from aurix.tts.language import detect_language, normalize_hinglish

SAMPLES = ("Hello Sir, CPU usage is 25%.", "नमस्ते सर।",
           "Aap kaise hain, Sir?", "Aapka swagat hai; jab zarurat ho, bataiyega.",
           "Sir, aapki battery low hai. Charger connect kar lijiye.")

def main():
    for fn in (detect_language, normalize_hinglish):
        times=[]
        for i in range(10000):
            text=SAMPLES[i%len(SAMPLES)]
            start=perf_counter_ns()
            fn(text)
            times.append((perf_counter_ns()-start)/1e6)
        times.sort()
        print(f"{fn.__name__}: samples={len(times)} median={median(times):.6f} ms P95={times[9499]:.6f} ms max={max(times):.6f} ms")

if __name__ == "__main__":
    main()
