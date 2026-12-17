from collections import Counter
from statistics import median
from time import perf_counter
from aurix.automation.peripherals.usb_provider import native_query,wmi_query

def signature(rows, fields):
    result=Counter()
    for row in rows:
        result[tuple(row[k] for k in fields)] += row['occurrences']
    return result

def main():
    times=[[],[]]
    for _ in range(10):
        results=[]
        for i,fn in enumerate((wmi_query,native_query)):
            start=perf_counter(); rows=fn(); times[i].append((perf_counter()-start)*1000); results.append(rows)
        for fields in [('category',),('name','category','manufacturer'),('name','category','manufacturer','status')]:
            a,b=(signature(r,fields) for r in results)
            print(fields,'match:',a==b,'WMI only:',dict(a-b),'native only:',dict(b-a))
    for name,t in zip(('WMI','SetupAPI'),times): print(name,'median ms:',median(t),'max ms:',max(t))
if __name__=='__main__': main()
