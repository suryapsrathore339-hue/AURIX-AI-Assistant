from collections import Counter
from .models import clean

CLASSES = frozenset(("usb", "usbdevice", "hidclass", "keyboard", "mouse"))
QUERY = ("SELECT Name, PNPClass, Manufacturer, Status FROM Win32_PnPEntity "
         "WHERE Present = TRUE AND (PNPClass = 'USB' OR PNPClass = 'USBDevice' "
         "OR PNPClass = 'HIDClass' OR PNPClass = 'Keyboard' OR PNPClass = 'Mouse')")

def group(rows):
    counts = Counter()
    for row in rows:
        name, category, manufacturer, status = (clean(row.get(k)) for k in ("Name", "PNPClass", "Manufacturer", "Status"))
        if name and category and category.casefold() in CLASSES:
            counts[name, category.casefold(), manufacturer, status] += 1
    return [dict(name=n, category=c, manufacturer=m, status=s, occurrences=count)
            for (n,c,m,s),count in counts.items()]

def _read(client):
    locator = service = records = record = None
    try:
        locator = client.Dispatch("WbemScripting.SWbemLocator")
        service = locator.ConnectServer(".", r"root\CIMV2")
        records = service.ExecQuery(QUERY)
        return group([{k:getattr(record,k,None) for k in ("Name","PNPClass","Manufacturer","Status")} for record in records])
    finally:
        record = records = service = locator = None

def query():
    import pythoncom
    import win32com.client
    pythoncom.CoInitializeEx(pythoncom.COINIT_APARTMENTTHREADED)
    try:
        return _read(win32com.client)
    finally:
        pythoncom.CoUninitialize()

# Preserve the original WMI implementation as a fallback.
wmi_query = query


def native_rows():
    import ctypes as c
    from ctypes import wintypes as w
    api = c.WinDLL('setupapi', use_last_error=True)
    cfg = c.WinDLL('cfgmgr32')
    class Device(c.Structure):
        _fields_ = [('cbSize', w.DWORD), ('ClassGuid', c.c_byte * 16),
                    ('DevInst', w.DWORD), ('Reserved', c.c_size_t)]
    def bind(lib, name, args, result):
        fn = getattr(lib, name)
        fn.argtypes, fn.restype = args, result
        return fn
    open_set = bind(api, 'SetupDiGetClassDevsW', [c.c_void_p,w.LPCWSTR,w.HWND,w.DWORD],w.HANDLE)
    enum = bind(api,'SetupDiEnumDeviceInfo',[w.HANDLE,w.DWORD,c.POINTER(Device)],w.BOOL)
    close = bind(api,'SetupDiDestroyDeviceInfoList',[w.HANDLE],w.BOOL)
    prop = bind(api,'SetupDiGetDeviceRegistryPropertyW',[w.HANDLE,c.POINTER(Device),w.DWORD,c.POINTER(w.DWORD),c.c_void_p,w.DWORD,c.POINTER(w.DWORD)],w.BOOL)
    status = bind(cfg,'CM_Get_DevNode_Status',[c.POINTER(w.ULONG),c.POINTER(w.ULONG),w.DWORD,w.ULONG],w.ULONG)
    handle = open_set(None,None,None,6)
    if handle == c.c_void_p(-1).value or not handle:
        raise c.WinError(c.get_last_error())
    def read(device, key):
        buf = c.create_unicode_buffer(2048)
        kind, needed = w.DWORD(), w.DWORD()
        if not prop(handle,c.byref(device),key,c.byref(kind),buf,c.sizeof(buf),c.byref(needed)):
            error = c.get_last_error()
            if error in (13, 1168):
                return None
            raise c.WinError(error)
        return buf.value if kind.value == 1 else None
    rows = []
    try:
        index = 0
        while True:
            device = Device()
            device.cbSize = c.sizeof(device)
            if not enum(handle,index,c.byref(device)):
                error = c.get_last_error()
                if error == 259:
                    break
                raise c.WinError(error)
            index += 1
            category = read(device,7)
            if not category or category.casefold() not in CLASSES:
                continue
            name = read(device,12) or read(device,0)
            manufacturer = read(device,11)
            flags, problem = w.ULONG(), w.ULONG()
            rc = status(c.byref(flags),c.byref(problem),device.DevInst,0)
            state = None if rc else ('Error' if flags.value & 0x400 else 'OK' if flags.value & 8 else 'Unknown')
            rows.append(dict(Name=name,PNPClass=category,Manufacturer=manufacturer,Status=state))
        return rows
    finally:
        close(handle)


def native_query():
    return group(native_rows())


def query():
    try:
        return native_query()
    except (OSError, AttributeError):
        return wmi_query()
