from statistics import median
from time import perf_counter_ns
from aurix.personalization.conversation import parse_social, SocialResponseSelector, ALIASES

def main():
    selector=SocialResponseSelector()
    phrases=tuple(ALIASES)+("open chrome","hello open chrome","explain Python")
    for name,operation in (
        ("Intent recognition",lambda i:parse_social(phrases[i%len(phrases)])),
        ("Response selection",lambda i:selector.next(("english","hindi","hinglish")[i%3],"casual")),
    ):
        times=[]
        for i in range(10000):
            start=perf_counter_ns()
            operation(i)
            times.append((perf_counter_ns()-start)/1e6)
        times.sort()
        print(f"{name}: median={median(times):.6f} ms P95={times[9499]:.6f} ms max={max(times):.6f} ms")
    print("Registered social phrases:",len(ALIASES))

if __name__=="__main__":
    main()
