
"""Experimental two-stage multilingual intent classifier."""

import json
import logging

from pathlib import Path
from time import perf_counter

import joblib
import numpy as np

from aurix.intelligence.classifier import SUPPORTED_INTENTS
from aurix.intelligence.guard import inspect_context
from aurix.intelligence.models import IntentPrediction


logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_MODEL_DIR = ROOT / "models" / "intents" / "v4"


class TwoStageIntentClassifier:

    """Predict supported intents without executing commands."""

    def __init__(self, model_dir=DEFAULT_MODEL_DIR):

        self.model_dir = Path(model_dir)

        self._bundle = None
        self._config = None

    @property
    def is_loaded(self) -> bool:

        return self._bundle is not None

    def load_model(self) -> None:

        if self.is_loaded:
            return

        config_path = (
            self.model_dir / "threshold_config.json"
        )

        config = json.loads(
            config_path.read_text(encoding="utf-8-sig")
        )

        if config["model"] != "best_candidate.joblib":
            raise ValueError("Unexpected model filename")

        if config["guard"] != "guard_v2":
            raise ValueError("Unexpected guard version")

        scope_threshold = float(
            config["scope_threshold"]
        )

        score_threshold = float(
            config["score_threshold"]
        )

        margin_threshold = float(
            config["margin_threshold"]
        )

        if not (
            np.isfinite(scope_threshold)
            and 0 <= scope_threshold <= 1
        ):
            raise ValueError("Invalid scope threshold")

        if not np.isfinite(score_threshold):
            raise ValueError("Invalid score threshold")

        if not (
            np.isfinite(margin_threshold)
            and margin_threshold >= 0
        ):
            raise ValueError("Invalid margin threshold")

        # Only load trusted, locally generated model files.

        bundle = joblib.load(
            self.model_dir / "best_candidate.joblib"
        )

        if bundle["version"] != "4.0-experimental":
            raise ValueError("Unexpected model version")

        scope = bundle["scope_classifier"]
        intent = bundle["intent_classifier"]

        if set(scope.classes_) != {0, 1}:
            raise ValueError("Invalid scope classes")

        if set(intent.classes_) != SUPPORTED_INTENTS:
            raise ValueError("Invalid intent classes")

        self._config = {
            "scope_threshold": scope_threshold,
            "score_threshold": score_threshold,
            "margin_threshold": margin_threshold,
        }

        self._bundle = bundle

    def predict(self, text: str) -> IntentPrediction:

        start = perf_counter()

        safe_text = text if isinstance(text, str) else ""

        def result(reason, **kwargs):

            return IntentPrediction(
                text=safe_text,
                reason=reason,
                inference_time=perf_counter() - start,
                **kwargs,
            )

        try:

            guard = inspect_context(text)

            if not guard.allowed:
                return result(guard.reason)

            self.load_model()

            bundle = self._bundle
            config = self._config

            X = bundle["extractor"].transform([text])

            scope = bundle["scope_classifier"]

            probabilities = np.asarray(
                scope.predict_proba(X)
            )

            if probabilities.shape != (1, 2):
                raise ValueError("Invalid scope output")

            if not np.all(np.isfinite(probabilities)):
                raise ValueError("Invalid probabilities")

            if np.any(probabilities < 0) or np.any(
                probabilities > 1
            ):
                raise ValueError("Invalid probability range")

            scope_index = list(
                scope.classes_
            ).index(1)

            probability = float(
                probabilities[0, scope_index]
            )

            if probability < config["scope_threshold"]:

                return result(
                    "low_scope_probability",
                    scope_probability=probability,
                )

            classifier = bundle["intent_classifier"]

            scores = np.asarray(
                classifier.decision_function(X)
            )

            if scores.shape != (
                1, len(SUPPORTED_INTENTS)
            ):
                raise ValueError("Invalid score shape")

            if not np.all(np.isfinite(scores)):
                raise ValueError("Invalid decision scores")

            scores = scores[0]

            ranked = np.argsort(scores)

            best = ranked[-1]
            second = ranked[-2]

            candidate = str(
                classifier.classes_[best]
            )

            second_intent = str(
                classifier.classes_[second]
            )

            score = float(scores[best])

            margin = float(
                scores[best] - scores[second]
            )

            accepted = False

            if candidate not in SUPPORTED_INTENTS:

                reason = "unsupported_intent"

            elif score < config["score_threshold"]:

                reason = "low_intent_score"

            elif margin < config["margin_threshold"]:

                reason = "low_intent_margin"

            else:

                accepted = True
                reason = "accepted"

            return result(
                reason,
                intent=candidate if accepted else "unknown",
                accepted=accepted,
                candidate_intent=candidate,
                second_intent=second_intent,
                decision_score=score,
                margin=margin,
                scope_probability=probability,
            )

        except Exception:

            logger.warning(
                "Experimental intent classification failed.",
                exc_info=True,
            )

            return result("classification_error")
