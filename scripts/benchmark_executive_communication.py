"""Compare response length and rendering latency on the same synthetic evidence."""
from statistics import median
from time import perf_counter
from aurix.executive.observations import Execution, Observation, Metric, Process
from aurix.executive.communication import concise
from aurix.executive.reasoning import interpret

def fixture(cpu, ram, disk):
    return Execution("completed", (
        Observation("resource_status","completed",metrics=(
            Metric("cpu_percent",cpu),Metric("ram_percent",ram),
            Metric("ram_available_bytes",int(16*2**30*(1-ram/100))),Metric("swap_percent",2.6),
            Metric("disk_percent",disk),Metric("disk_free_bytes",int(475*2**30*(1-disk/100))))),
        Observation("top_processes","completed",processes=tuple(
            Process(f"ExampleApp{i}",i,600*2**20-i*20*2**20) for i in range(5)),provider="fixture"),
    ))

def main():
    for name, observation in (("normal",fixture(5,65,41)),("high_ram",fixture(5,91,41)),
                              ("high_cpu",fixture(95,65,41)),("full_disk",fixture(5,65,95))):
        for hinglish in (False,True):
            texts=[]
            results=[]
            for render in (interpret,concise):
                times=[]
                for _ in range(1000):
                    start=perf_counter()
                    text=render(observation,performance=True,hinglish=hinglish)
                    times.append((perf_counter()-start)*1000)
                texts.append(text)
                results.append(median(times))
            old,new=map(len,texts)
            print(f"{name} | {'Hinglish' if hinglish else 'English'} | detailed={old} chars / {results[0]:.4f}ms | concise={new} chars / {results[1]:.4f}ms | reduction={(1-new/old)*100:.2f}%")
            print(texts[1])
    print("Synthetic rendering benchmark only; not language-quality or live system latency.")

if __name__=="__main__":
    main()
