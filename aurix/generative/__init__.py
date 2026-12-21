"""Optional local generative intelligence; no runtime initialization on import."""
from .models import GenerationConfig, GenerationResult, PRIMARY_MODEL, SECONDARY_MODEL
from .provider import OllamaProvider

__all__ = ["GenerationConfig", "GenerationResult", "OllamaProvider",
           "PRIMARY_MODEL", "SECONDARY_MODEL"]
