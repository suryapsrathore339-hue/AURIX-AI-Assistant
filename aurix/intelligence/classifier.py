
"""Hybrid multilingual intent classifier for AURIX."""

import logging
from pathlib import Path
from time import perf_counter

import joblib
import numpy as np

from aurix.intelligence.guard import inspect_command
from aurix.intelligence.models import IntentPrediction


logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_MODEL_PATH = (
    ROOT / "models" / "intents" / "svm_default.joblib"
)

SUPPORTED_INTENTS = frozenset({
    "system.cpu",
    "system.ram",
    "system.battery",
    "system.disk",
    "system.info",
    "system.uptime",
    "utility.time",
    "utility.date",
    "personality.greeting",
    "personality.identity",
    "assistant.help",
    "assistant.version",
})


class IntentClassifier:
    """Classify commands without executing any actions."""

    def __init__(
        self,
        model_path=DEFAULT_MODEL_PATH,
        score_threshold: float = -0.60,
        margin_threshold: float = 0.30,
    ):

        self.model_path = Path(model_path)

        self.score_threshold = float(score_threshold)
        self.margin_threshold = float(margin_threshold)

        if not np.isfinite(self.score_threshold):
            raise ValueError("Invalid score threshold")

        if (
            not np.isfinite(self.margin_threshold)
            or self.margin_threshold < 0
        ):
            raise ValueError("Invalid margin threshold")

        self._pipeline = None
        self._classes = None

    @property
    def is_loaded(self) -> bool:
        return self._pipeline is not None

    def load_model(self) -> None:
        """Load the locally trained model only once."""

        if self.is_loaded:
            return

        if not self.model_path.is_file():
            raise FileNotFoundError(self.model_path)

        pipeline = joblib.load(self.model_path)

        classes = np.asarray(
            pipeline.named_steps["classifier"].classes_
        )

        expected = SUPPORTED_INTENTS | {"unknown"}

        if set(classes) != expected:
            raise ValueError("Unexpected model intent classes")

        self._classes = classes
        self._pipeline = pipeline

    def predict(self, text: str) -> IntentPrediction:
        """Apply linguistic guards and uncertainty rejection."""

        start = perf_counter()

        guard = inspect_command(text)

        if not guard.allowed:

            return IntentPrediction(
                text=text if isinstance(text, str) else "",
                reason=guard.reason,
                inference_time=perf_counter() - start,
            )

        try:

            self.load_model()

            scores = np.asarray(
                self._pipeline.decision_function([text])
            )

            if scores.shape != (1, len(self._classes)):
                raise ValueError("Invalid model output shape")

            scores = scores[0]

            if not np.all(np.isfinite(scores)):
                raise ValueError("Invalid decision scores")

            ranked = np.argsort(scores)

            best_index = ranked[-1]
            second_index = ranked[-2]

            best_intent = str(self._classes[best_index])
            second_intent = str(self._classes[second_index])

            best_score = float(scores[best_index])

            margin = float(
                scores[best_index] - scores[second_index]
            )

            accepted = False

            if best_intent == "unknown":
                reason = "unknown_intent"

            elif best_intent not in SUPPORTED_INTENTS:
                reason = "unsupported_intent"

            elif best_score < self.score_threshold:
                reason = "low_decision_score"

            elif margin < self.margin_threshold:
                reason = "ambiguous_intent"

            else:
                accepted = True
                reason = "accepted"

            return IntentPrediction(
                text=text,
                intent=best_intent if accepted else "unknown",
                decision_score=best_score,
                margin=margin,
                accepted=accepted,
                reason=reason,
                inference_time=perf_counter() - start,
                candidate_intent=best_intent,
                second_intent=second_intent,
            )

        except Exception:

            logger.exception("Intent classification failed")

            return IntentPrediction(
                text=text,
                reason="classification_error",
                inference_time=perf_counter() - start,
            )
