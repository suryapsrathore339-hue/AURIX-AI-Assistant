"""Trusted response provenance for offline-only personalized social speech.

This marker is created by the application, never inferred from user text or
stored memory values. It is distinct from the text-only MemoryResponse.
"""


class LocalSpeechResponse(str):
    """A bounded social template allowed to speak only through local TTS."""
    __slots__ = ()


class GeneratedResponse(LocalSpeechResponse):
    """Untrusted advisory model text; rendered literally and spoken locally only."""
    __slots__ = ()
