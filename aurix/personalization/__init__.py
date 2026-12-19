"""Personalization intelligence primitives."""
from .profile import OPTIONS, ProfileController, ProfileResult, UserProfile, normalize_preference

__all__ = ["OPTIONS", "ProfileController", "ProfileResult", "UserProfile", "normalize_preference"]

from .context import ContextItem, ContextPlan, ContextResult, ContextRetriever, plan_context

__all__ += ["ContextItem", "ContextPlan", "ContextResult", "ContextRetriever", "plan_context"]

from .personality import PersonalityEngine, PersonalizedResponse, ResponsePolicy, Situation, select_policy

__all__ += ["PersonalityEngine", "PersonalizedResponse", "ResponsePolicy", "Situation", "select_policy"]
