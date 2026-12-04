from aurix.config import config
from aurix.core.command import Command, CommandCategory
from aurix.personality.responses import Personality


def register_personality_commands(registry, personality: Personality):

    def identity():
        return (
            f"I am {config.assistant_name}, "
            "your personal intelligent assistant. "
            "Currently under development, "
            "but already quite ambitious."
        )

    registry.register(
        Command(
            name="hello",
            handler=personality.greet,
            category=CommandCategory.PERSONALITY,
            description="Greet the user",
            aliases=("hi", "hey", "namaste"),
            intent="greeting"
        )
    )

    registry.register(
        Command(
            name="who are you",
            handler=identity,
            category=CommandCategory.PERSONALITY,
            description="Introduce AURIX",
            aliases=("identity", "introduce yourself"),
            intent="identity"
        )
    )