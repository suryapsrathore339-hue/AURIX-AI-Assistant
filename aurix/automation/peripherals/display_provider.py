from .models import clean, integer

def normalize(name, rect, primary, mode=None):
    name = clean(name)
    if not name or len(rect)!=4 or any(type(x) is not int for x in rect):
        return None
    w,h=rect[2]-rect[0],rect[3]-rect[1]
    if w<=0 or h<=0 or type(primary) is not bool:
        return None
    return dict(name=name,desktop_width=w,desktop_height=h,primary=primary,mode_width=integer(getattr(mode,"PelsWidth",None),1),mode_height=integer(getattr(mode,"PelsHeight",None),1),refresh_hz=integer(getattr(mode,"DisplayFrequency",None),1))

def query():
    import win32api
    import win32con
    rows=[]
    for monitor,_,rect in win32api.EnumDisplayMonitors():
        info=win32api.GetMonitorInfo(monitor)
        try:
            mode=win32api.EnumDisplaySettings(info["Device"],win32con.ENUM_CURRENT_SETTINGS)
        except Exception:
            mode=None
        row=normalize(info["Device"],rect,bool(info["Flags"] & 1),mode)
        if row is not None:
            rows.append(row)
    return rows
