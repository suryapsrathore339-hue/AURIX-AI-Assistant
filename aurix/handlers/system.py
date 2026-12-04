from aurix.core.command import Command, CommandCategory
from aurix.automation.system import SystemMonitor


def register_system_commands(registry, monitor: SystemMonitor):

    def cpu():
        return f"CPU utilisation is {monitor.get_cpu_usage()}%, Sir."

    def ram():
        memory = monitor.get_ram_info()

        return (
            f"RAM utilisation: {memory['percent']}%\n"
            f"Total RAM: {memory['total']} GiB\n"
            f"Available RAM: {memory['available']} GiB"
        )

    def battery():
        return f"Battery status: {monitor.get_battery()}"

    def disk():
        storage = monitor.get_disk_usage()

        return (
            f"Total storage: {storage['total']} GiB\n"
            f"Used storage: {storage['used']} GiB\n"
            f"Free storage: {storage['free']} GiB\n"
            f"Disk utilisation: {storage['percent']}%"
        )

    def system_status():
        info = monitor.get_system_info()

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

    commands = [
        Command(
            name="cpu",
            handler=cpu,
            category=CommandCategory.SYSTEM,
            description="Check CPU utilisation",
            aliases=("cpu usage", "processor usage"),
            intent="cpu_status"
        ),

        Command(
            name="ram",
            handler=ram,
            category=CommandCategory.SYSTEM,
            description="Check RAM utilisation",
            aliases=("ram usage", "memory usage"),
            intent="ram_status"
        ),

        Command(
            name="battery",
            handler=battery,
            category=CommandCategory.SYSTEM,
            description="Check battery status",
            aliases=("battery status", "charge", "battery level"),
            intent="battery_status"
        ),

        Command(
            name="disk",
            handler=disk,
            category=CommandCategory.SYSTEM,
            description="Check storage utilisation",
            aliases=("disk usage", "storage"),
            intent="disk_status"
        ),

        Command(
            name="system status",
            handler=system_status,
            category=CommandCategory.SYSTEM,
            description="Display complete system report",
            aliases=("system report", "system info"),
            intent="system_status"
        )
    ]

    for command in commands:
        registry.register(command)