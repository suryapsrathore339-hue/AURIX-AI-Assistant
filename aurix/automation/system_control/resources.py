import heapq
import os
import sys
import psutil


def pdh_records():
    import win32pdh as p
    query = p.OpenQuery()
    try:
        _, instances = p.EnumObjectItems(None, None, 'Process', p.PERF_DETAIL_WIZARD)
        counters = []
        counts = {}
        for name in instances:
            index = counts.get(name, 0)
            counts[name] = index + 1
            if name in ('_Total', 'Idle'):
                continue
            pair = [p.AddCounter(query, p.MakeCounterPath((None, 'Process', name, None, index, field))) for field in ('ID Process', 'Working Set')]
            counters.append((name, *pair))
        p.CollectQueryData(query)
        rows = []
        for name, pc, rc in counters:
            _, pid = p.GetFormattedCounterValue(pc, p.PDH_FMT_LONG)
            _, rss = p.GetFormattedCounterValue(rc, p.PDH_FMT_LARGE)
            rows.append(dict(pid=pid, name=name, rss=rss))
        return rows
    finally:
        p.CloseQuery(query)


def wmi_records():
    import win32com.client
    service = win32com.client.Dispatch('WbemScripting.SWbemLocator').ConnectServer('.', r'root\CIMV2')
    return [dict(pid=int(r.ProcessId), name=str(r.Name), rss=int(r.WorkingSetSize)) for r in service.ExecQuery('SELECT ProcessId, Name, WorkingSetSize FROM Win32_Process') if int(r.ProcessId)>0 and r.WorkingSetSize is not None]


def rank_records(rows, limit):
    seen = set()
    def validated():
        for row in rows:
            pid, name, rss = row['pid'], row['name'], row['rss']
            if type(pid) is not int or pid < 0 or type(rss) is not int or rss < 0 or not isinstance(name, str) or not name.strip() or pid in seen:
                raise ValueError('Invalid or duplicate process record')
            seen.add(pid)
            yield row
    return heapq.nlargest(limit, validated(), key=lambda p: (p['rss'], -p['pid']))


class ResourceController:
    def __init__(self, api=psutil, providers=None):
        self.api = api
        self.providers = providers if providers is not None else ((pdh_records, wmi_records) if api is psutil and sys.platform == 'win32' else ())
        self.last_provider = None
        self._sampled = False

    def snapshot(self):
        a = self.api
        cpu = a.cpu_percent(interval=0.1 if not self._sampled else None)
        self._sampled = True
        return dict(cpu_percent=cpu, physical_cores=a.cpu_count(logical=False), logical_cores=a.cpu_count(), frequency=a.cpu_freq(), memory=a.virtual_memory(), swap=a.swap_memory(), disk=a.disk_usage(os.path.abspath(os.sep)))

    def top_processes(self, limit=5):
        if type(limit) is not int or not 1 <= limit <= 50:
            raise ValueError('Invalid process limit')
        self.last_provider = None
        for provider in self.providers:
            try:
                rows = provider()
                result = rank_records(rows, limit)
                if not result:
                    raise ValueError('Empty provider')
                self.last_provider = provider.__name__
                return result
            except Exception:
                continue
        def records():
            for p in self.api.process_iter(['pid','name','memory_info']):
                try:
                    info = p.info
                    if info['memory_info'] is not None:
                        yield dict(pid=info['pid'], name=info['name'] or 'Unknown', rss=info['memory_info'].rss)
                except (psutil.Error, OSError, KeyError, AttributeError):
                    continue
        result = rank_records(records(), limit)
        self.last_provider = 'psutil'
        return result
