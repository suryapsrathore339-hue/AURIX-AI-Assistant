import psutil


def _capacity(value):
    return value if type(value) is int and 0 < value < 0xffffffff else None


def windows_battery_data():
    import win32com.client
    service = win32com.client.Dispatch('WbemScripting.SWbemLocator').ConnectServer('.', r'root\WMI')
    data = {}
    identity = None
    for cls, fields in [('BatteryStaticData', ('DesignedCapacity',)), ('BatteryFullChargedCapacity', ('FullChargedCapacity',)), ('BatteryCycleCount', ('CycleCount',)), ('BatteryStatus', ('Charging','Discharging','PowerOnline','RemainingCapacity','DischargeRate','ChargeRate','Voltage'))]:
        try:
            rows = list(service.ExecQuery('SELECT * FROM ' + cls))
            if len(rows) != 1:
                continue
            row = rows[0]
            name = str(row.InstanceName)
            if identity is None:
                identity = name
            if name != identity:
                continue
            for field in fields:
                data[field] = getattr(row, field, None)
        except Exception:
            continue
    return data


class BatteryController:
    def __init__(self, reader=windows_battery_data, sensor=psutil.sensors_battery):
        self.reader, self.sensor = reader, sensor

    def snapshot(self):
        try:
            battery = self.sensor()
        except Exception:
            battery = None
        try:
            data = self.reader()
        except Exception:
            data = {}
        design = _capacity(data.get('DesignedCapacity'))
        full = _capacity(data.get('FullChargedCapacity'))
        remaining = _capacity(data.get('RemainingCapacity'))
        rate = _capacity(data.get('DischargeRate'))
        health = 100 * full / design if design and full else None
        cycles = data.get('CycleCount')
        return dict(percent=battery.percent if battery else None,
                    plugged=battery.power_plugged if battery else None,
                    runtime_seconds=battery.secsleft if battery and battery.secsleft >= 0 and not battery.power_plugged else None,
                    design_mwh=design, full_mwh=full, health_percent=health,
                    wear_percent=max(0,100-health) if health is not None else None,
                    cycles=cycles if type(cycles) is int and 0 <= cycles < 0xffffffff else None,
                    charging=data.get('Charging'), discharging=data.get('Discharging'),
                    remaining_mwh=remaining, discharge_mw=rate,
                    energy_runtime_seconds=3600*remaining/rate if remaining and rate and data.get('Discharging') is True else None,
                    voltage_mv=_capacity(data.get('Voltage')))
