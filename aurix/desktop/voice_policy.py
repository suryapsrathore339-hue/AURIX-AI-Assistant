"""Conservative desktop speech policy; retain response provenance."""
from aurix.handlers.memory import MemoryResponse


def speak_response(manager, response):
    if not isinstance(response, str) or isinstance(response, MemoryResponse):
        return None
    # All desktop responses remain local until explicit online consent exists.
    return manager.speak(response, sensitive=True)
