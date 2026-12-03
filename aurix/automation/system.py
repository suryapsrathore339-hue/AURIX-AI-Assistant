import psutil
import platform
from pathlib import Path


class SystemMonitor:

    def get_cpu_usage(self):
        return psutil.cpu_percent(interval=1)

    def get_cpu_count(self):
        return psutil.cpu_count(logical=True)

    def get_ram_usage(self):
        return psutil.virtual_memory().percent

    def get_ram_info(self):
        memory = psutil.virtual_memory()

        return {
            "total": round(memory.total / (1024 ** 3), 2),
            "used": round(memory.used / (1024 ** 3), 2),
            "available": round(memory.available / (1024 ** 3), 2),
            "percent": memory.percent
        }

    def get_battery(self):
        battery = psutil.sensors_battery()

        if battery is None:
            return "Battery information unavailable."

        status = (
            "Charging" if battery.power_plugged
            else "Discharging"
        )

        return f"{battery.percent}% | {status}"

    def get_disk_usage(self):
        drive = Path.home().anchor
        disk = psutil.disk_usage(drive)

        return {
            "total": round(disk.total / (1024 ** 3), 2),
            "used": round(disk.used / (1024 ** 3), 2),
            "free": round(disk.free / (1024 ** 3), 2),
            "percent": disk.percent
        }

    def get_system_info(self):
        return {
            "os": platform.system(),
            "processor": platform.processor(),
            "cpu_cores": self.get_cpu_count(),
            "cpu_usage": self.get_cpu_usage(),
            "ram": self.get_ram_info(),
            "battery": self.get_battery(),
            "disk": self.get_disk_usage()
        }