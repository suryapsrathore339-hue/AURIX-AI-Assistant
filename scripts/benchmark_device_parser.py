from statistics import median
from time import perf_counter_ns
from aurix.handlers.device_intelligence import parse

def main():
    commands=('processor information','audio devices detailed','open github','search web Python ML','open website https://python.org','battery status','open github extra')
    times=[]
    for i in range(10000):
        start=perf_counter_ns(); parse(commands[i%len(commands)]); times.append((perf_counter_ns()-start)/1e6)
    print('Samples:',len(times),'median ms:',median(times),'max ms:',max(times))
if __name__=='__main__': main()
