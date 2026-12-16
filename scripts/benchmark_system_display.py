from statistics import median
from time import perf_counter_ns
from aurix.automation.system_control import DisplayController

def main():
    controller = DisplayController()
    samples = []
    for i in range(23):
        start = perf_counter_ns()
        result = controller.execute('status')
        elapsed = (perf_counter_ns()-start)/1e6
        if result.status != 'completed':
            raise RuntimeError(result.reason)
        if i >= 3:
            samples.append(elapsed)
    print('Warm brightness query median (ms):', median(samples))

if __name__ == '__main__':
    main()
