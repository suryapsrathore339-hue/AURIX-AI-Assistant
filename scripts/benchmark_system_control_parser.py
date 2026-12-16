from time import perf_counter_ns
from statistics import median
from aurix.handlers.system_control import parse
if __name__=='__main__':
    samples=[]
    for _ in range(10000):
        start=perf_counter_ns(); parse('set brightness 70'); samples.append((perf_counter_ns()-start)/1e6)
    print('Parser median (ms):',median(samples))
