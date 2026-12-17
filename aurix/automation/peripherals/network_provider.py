from .models import clean, integer

def normalize(stats):
    rows=[]
    for name,stat in stats.items():
        name=clean(name)
        if not name or type(stat.isup) is not bool:
            continue
        rows.append(dict(name=name,is_up=stat.isup,link_mbps=integer(stat.speed,1) if stat.isup else None,mtu=integer(stat.mtu,1)))
    return rows

def query():
    import psutil
    return normalize(psutil.net_if_stats())
