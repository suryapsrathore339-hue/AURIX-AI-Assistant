from statistics import median
from time import perf_counter_ns
from aurix.automation.browser import validate_url

def main():
    url = "https://github.com/search?q=machine+learning"
    for _ in range(500): validate_url(url)
    samples=[]
    for _ in range(10000):
        start=perf_counter_ns(); validate_url(url); samples.append((perf_counter_ns()-start)/1e6)
    print("Samples:",len(samples),"median ms:",median(samples),"max ms:",max(samples))

if __name__ == "__main__": main()
