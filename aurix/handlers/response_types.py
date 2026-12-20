"""Trusted response provenance for offline-only personalized social speech.

This marker is created by the application, never inferred from user text or
stored memory values. It is distinct from the text-only MemoryResponse.
"""


class LocalSpeechResponse(str):
    """A bounded social template allowed to speak only through local TTS."""
    __slots__ = ()
