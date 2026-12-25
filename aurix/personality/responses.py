import random
from datetime import datetime

from aurix.config import config


class Personality:

    def greet(self):
        hour = datetime.now().hour

        if hour < 12:
            greeting = "Good morning"

        elif hour < 17:
            greeting = "Good afternoon"

        else:
            greeting = "Good evening"

        return (
            f"{greeting}, {config.user_title}. "
            "AURIX is online and ready."
        )

    def unknown_command(self):
        return "Sir, I couldn't identify that request. Could you rephrase it or type help for supported commands?"

    def goodbye(self):
        return (
            "Going offline, Sir. "
            "Try not to break anything without me."
        )