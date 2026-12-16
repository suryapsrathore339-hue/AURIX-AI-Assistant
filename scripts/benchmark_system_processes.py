from statistics import median
from time import perf_counter
from aurix.automation.system_control.resources import ResourceController

for k in (5,20):
    for label, controller in [('baseline',ResourceController(providers=())),('automatic',ResourceController())]:
        times=[]; providers=set()
        for _ in range(10):
            start=perf_counter(); rows=controller.top_processes(k); times.append((perf_counter()-start)*1000); providers.add(controller.last_provider)
        print(label,k,'median ms',round(median(times),4),'max ms',round(max(times),4),'providers',providers,'records',len(rows))
