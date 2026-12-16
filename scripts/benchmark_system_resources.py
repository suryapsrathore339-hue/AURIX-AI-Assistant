from statistics import median
from time import perf_counter
from aurix.automation.system_control import ResourceController

if __name__ == '__main__':
    c=ResourceController()
    for _ in range(3): c.snapshot()
    times=[]
    for _ in range(20):
        start=perf_counter(); c.snapshot(); times.append((perf_counter()-start)*1000)
    print('Warm resource snapshot median (ms):',median(times))
