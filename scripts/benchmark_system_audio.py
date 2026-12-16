from statistics import median
from time import perf_counter_ns
from aurix.automation.system_control import AudioController

def measure(fn, count):
    samples = []
    for _ in range(count):
        start = perf_counter_ns()
        fn()
        samples.append((perf_counter_ns()-start)/1e6)
    return median(samples)

def main():
    controller = AudioController()
    def query():
        result = controller.execute('status')
        if result.status != 'completed':
            raise RuntimeError(result.reason)
    query()
    print('Warm query median (ms):', measure(query, 100))
    print('Validation median (ms):', measure(lambda:controller.valid_level(75),10000))

if __name__ == '__main__':
    main()
