from time import perf_counter
from statistics import median
from aurix.automation.hardware import HardwareController

def main():
    c=HardwareController(); cold=[]; warm=[]
    for _ in range(5):
        t=perf_counter(); r=c.snapshot(refresh=True); cold.append((perf_counter()-t)*1000)
        print('Cold status:',{k:v.status for k,v in r.items()})
    for _ in range(100):
        t=perf_counter(); r=c.snapshot(); warm.append((perf_counter()-t)*1000)
        if not all(v.cached for v in r.values()): print('Incomplete cache hit; warm benchmark invalid'); return
    print('Cold median ms:',median(cold),'Warm median ms:',median(warm),'Warm max ms:',max(warm),'Ratio:',median(cold)/median(warm))
if __name__=='__main__': main()
