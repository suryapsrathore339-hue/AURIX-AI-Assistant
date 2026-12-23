"""AURIX conversational affect signals; opt-in consumers only."""
from .models import AffectResult
from .signals import infer_affect

__all__ = ["AffectResult", "infer_affect"]
