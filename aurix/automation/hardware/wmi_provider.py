
from types import MappingProxyType


SCHEMA = MappingProxyType({
    "processor": (
        "Win32_Processor",
        (
            "Name",
            "Manufacturer",
            "NumberOfCores",
            "NumberOfLogicalProcessors",
            "MaxClockSpeed",
        ),
    ),
    "gpu": (
        "Win32_VideoController",
        ("Name", "DriverVersion", "VideoProcessor"),
    ),
    "ram": (
        "Win32_PhysicalMemory",
        (
            "Manufacturer",
            "Capacity",
            "Speed",
            "ConfiguredClockSpeed",
            "SMBIOSMemoryType",
        ),
    ),
    "motherboard": (
        "Win32_BaseBoard",
        ("Manufacturer", "Product", "Version"),
    ),
    "bios": (
        "Win32_BIOS",
        ("Manufacturer", "SMBIOSBIOSVersion"),
    ),
    "storage": (
        "Win32_DiskDrive",
        ("Model", "Size", "InterfaceType", "MediaType"),
    ),
    "computer": (
        "Win32_ComputerSystem",
        (
            "Manufacturer",
            "Model",
            "SystemType",
            "TotalPhysicalMemory",
        ),
    ),
})


NUMERIC = frozenset((
    "NumberOfCores",
    "NumberOfLogicalProcessors",
    "MaxClockSpeed",
    "Capacity",
    "Speed",
    "ConfiguredClockSpeed",
    "SMBIOSMemoryType",
    "Size",
    "TotalPhysicalMemory",
))


def normalize(field, value):
    if field in NUMERIC:
        if (
            type(value) is str
            and value.isascii()
            and value.isdecimal()
            and len(value) <= 20
        ):
            value = int(value)

        return (
            value
            if type(value) is int and 0 < value < 2**64
            else None
        )

    if type(value) is str:
        value = " ".join(value.split())

        if (
            value
            and len(value) <= 512
            and all(c.isprintable() for c in value)
        ):
            return value

    return None


def _query_records(client, table, fields):
    locator = None
    service = None
    records = None
    record = None

    try:
        locator = client.Dispatch(
            "WbemScripting.SWbemLocator"
        )

        service = locator.ConnectServer(
            ".", r"root\CIMV2"
        )

        statement = (
            f"SELECT {', '.join(fields)} FROM {table}"
        )

        records = service.ExecQuery(statement)
        rows = []

        for record in records:
            rows.append({
                field: normalize(
                    field,
                    getattr(record, field, None),
                )
                for field in fields
            })

        return rows

    finally:
        record = None
        records = None
        service = None
        locator = None


def query(category):
    table, fields = SCHEMA[category]

    import pythoncom
    import win32com.client

    pythoncom.CoInitializeEx(
        pythoncom.COINIT_APARTMENTTHREADED
    )

    try:
        return _query_records(
            win32com.client,
            table,
            fields,
        )

    finally:
        pythoncom.CoUninitialize()
