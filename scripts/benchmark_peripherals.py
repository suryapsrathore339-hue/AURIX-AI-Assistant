from statistics import median
from time import perf_counter
from aurix.automation.peripherals import PeripheralController

def main():
    c=PeripheralController()
    for category in ("usb","audio","display","network"):
        times=[]
        for _ in range(10):
            start=perf_counter()
            result=c.get(category)
            elapsed=(perf_counter()-start)*1000
            if result.status!="completed":
                print(category,result.status,result.reason)
                break
            times.append(elapsed)
        if len(times)==10:
            print(category,"records:",len(result.records),"median ms:",median(times),"max ms:",max(times))

if __name__=="__main__":
    main()
