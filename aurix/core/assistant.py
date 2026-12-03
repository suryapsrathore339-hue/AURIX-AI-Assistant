from datetime import datetime

from aurix.config import config
from aurix.personality.responses import Personality
from aurix.automation.system import SystemMonitor


class Aurix:

    def __init__(self):
        self.personality = Personality()
        self.monitor = SystemMonitor()

    def process_command(self, command):
        command = command.lower().strip()

        if command in {"hello", "hi", "hey", "namaste"}:
            return self.personality.greet()

        elif command in {"time", "what is the time"}:
            current_time = datetime.now().strftime("%I:%M %p")

            return f"Sir, the current time is {current_time}."

        elif command in {"date", "today's date"}:
            date = datetime.now().strftime("%d %B %Y")

            return f"Today's date is {date}, Sir."

        elif command in {"cpu", "cpu usage"}:
            usage = self.monitor.get_cpu_usage()

            return f"CPU utilisation is {usage}%, Sir."

        elif command in {"ram", "ram usage"}:
            memory = self.monitor.get_ram_info()

            return (
                f"RAM utilisation: {memory['percent']}%\n"
                f"Total RAM: {memory['total']} GiB\n"
                f"Available RAM: {memory['available']} GiB"
            )

        elif command == "battery":
            return f"Battery status: {self.monitor.get_battery()}"

        elif command in {"disk", "disk usage"}:
            disk = self.monitor.get_disk_usage()

            return (
                f"Total storage: {disk['total']} GiB\n"
                f"Used storage: {disk['used']} GiB\n"
                f"Free storage: {disk['free']} GiB\n"
                f"Disk utilisation: {disk['percent']}%"
            )

        elif command == "system status":
            info = self.monitor.get_system_info()

            return (
                f"System report, Sir.\n"
                f"OS: {info['os']}\n"
                f"Processor: {info['processor']}\n"
                f"Logical CPU cores: {info['cpu_cores']}\n"
                f"CPU usage: {info['cpu_usage']}%\n"
                f"RAM usage: {info['ram']['percent']}%\n"
                f"Battery: {info['battery']}\n"
                f"Disk usage: {info['disk']['percent']}%"
            )

        elif command == "who are you":
            return (
                f"I am {config.assistant_name}, "
                "your personal intelligent assistant. "
                "Currently under development, "
                "but already quite ambitious."
            )

        elif command == "version":
            return f"AURIX version {config.version}"

        elif command == "help":
            return (
                "Available commands:\n"
                "hello, time, date, cpu, ram,\n"
                "battery, disk usage, system status,\n"
                "who are you, version, help, exit"
            )

        return self.personality.unknown_command()