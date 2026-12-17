from threading import RLock
from types import MappingProxyType
from .models import HardwareResult
from .cache import HardwareCache
from . import wmi_provider, gpu_provider

class HardwareController:
    def __init__(self, reader=wmi_provider.query, gpu_reader=gpu_provider.query, ttl=300, clock=None):
        self.reader,self.gpu_reader=reader,gpu_reader
        self.cache=HardwareCache(ttl,**({'clock':clock} if clock is not None else {}))
        self.lock=RLock()

    def get(self, category, *, refresh=False):
        if type(category) is not str or category not in (*wmi_provider.SCHEMA,'gpu_telemetry') or type(refresh) is not bool:
            return HardwareResult('rejected',reason='Invalid category or refresh flag')
        with self.lock:
            dynamic=category=='gpu_telemetry'
            if not dynamic and not refresh:
                hit=self.cache.get(category)
                if hit is not None: return HardwareResult('completed',hit,True)
            if refresh and not dynamic:
                self.cache.entries.pop(category,None)
            try:
                if dynamic:
                    rows=[{'Name':wmi_provider.normalize('Name',r.get('Name')), 'temperature_c':r.get('temperature_c') if type(r.get('temperature_c')) is int and -40<=r['temperature_c']<=150 else None,'utilization_percent':r.get('utilization_percent') if type(r.get('utilization_percent')) is int and 0<=r['utilization_percent']<=100 else None} for r in self.gpu_reader(True)]
                    rows=[r for r in rows if r['Name']]
                else:
                    fields=wmi_provider.SCHEMA[category][1]
                    rows=[{f:wmi_provider.normalize(f,r.get(f)) for f in fields} for r in self.reader(category)]
                    rows=[r for r in rows if any(v is not None for v in r.values())]
                    if category=='gpu':
                        try: native=list(self.gpu_reader(False))
                        except Exception: native=[]
                        for row in rows:
                            name=row.get('Name')
                            matches=[r for r in native if name and isinstance(r.get('Name'),str) and r['Name'].casefold()==name.casefold()]
                            unique=sum(1 for r in rows if r.get('Name')==name)==1
                            match=matches[0] if len(matches)==1 and unique else {}
                            row['vram_mib']=wmi_provider.normalize('Capacity',match.get('vram_mib'))
                            row['nvidia_driver']=wmi_provider.normalize('DriverVersion',match.get('nvidia_driver'))
                if not rows: return HardwareResult('unavailable',reason='No valid records')
                records=tuple(MappingProxyType(r) for r in rows)
                if not dynamic and not (category=='gpu' and any('nvidia' in (r.get('Name') or '').casefold() and r['vram_mib'] is None for r in rows)):
                    self.cache.put(category,records)
                return HardwareResult('completed',records)
            except Exception:
                return HardwareResult('unavailable',reason='Hardware provider unavailable')

    def snapshot(self, *, refresh=False):
        with self.lock:
            return {key:self.get(key,refresh=refresh) for key in wmi_provider.SCHEMA}

    def clear(self):
        with self.lock: self.cache.clear()
