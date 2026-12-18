from statistics import median
from time import perf_counter_ns
from aurix.handlers.memory import parse

def main():
    commands=("remember preference language as Python","recall language",
              "update language to Rust","search memories programming",
              "show memories","memory status","memory diagnostics","search web Python")
    samples=[]
    for i in range(10000):
        start=perf_counter_ns()
        parse(commands[i%len(commands)])
        samples.append((perf_counter_ns()-start)/1e6)
    samples.sort()
    print("Samples:",len(samples),"median ms:",round(median(samples),6),
          "P95 ms:",round(samples[9499],6),"max ms:",round(max(samples),6))
if __name__=="__main__":
    main()
