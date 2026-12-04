from datetime import datetime
import time
import psutil

from aurix.core.command import Command, CommandCategory


def register_utility_commands(registry):

    def current_time():
        value = datetime.now().strftime("%I:%M %p")
        return f"Sir, the current time is {value}."

    def current_date():
        value = datetime.now().strftime("%d %B %Y")
        return f"Today's date is {value}, Sir."

    def uptime():
        seconds = int(time.time() - psutil.boot_time())

        hours = seconds // 3600
        minutes = (seconds % 3600) // 60

        return (
            f"Your system has been running for "
            f"{hours} hours and {minutes} minutes, Sir."
        )

    commands = [
        Command(
            name="time",
            handler=current_time,
            category=CommandCategory.UTILITY,
            description="Display current time",
            aliases=("what is the time", "current time"),
            intent="get_time"
        ),

        Command(
            name="date",
            handler=current_date,
            category=CommandCategory.UTILITY,
            description="Display today's date",
            aliases=("today's date", "current date"),
            intent="get_date"
        ),

        Command(
            name="uptime",
            handler=uptime,
            category=CommandCategory.UTILITY,
            description="Display system uptime",
            aliases=("system uptime",),
            intent="system_uptime"
        )
    ]

    for command in commands:
        registry.register(command)