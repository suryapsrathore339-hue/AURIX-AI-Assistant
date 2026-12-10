import numpy as np
from aurix.audio.stream import AudioChunk
from aurix.wakeword.detector import WakeWordDetector


class FakeModel:
    def __init__(self, scores):
        self.scores = iter(scores)

    def predict(self, samples):
        return {"hey_aurix": next(self.scores)}

    def reset(self):
        pass


def run(scores, sequences=None, times=None):
    model = FakeModel(scores)
    clock = iter(times if times is not None else range(len(scores)))
    detector = WakeWordDetector(
        model_name="hey_aurix", threshold=0.97, cooldown=2,
        confirmation_frames=2, model_factory=lambda **kwargs: model,
        clock=lambda: next(clock),
    )
    if sequences is None:
        sequences = range(len(scores))
    return [detector.predict(AudioChunk(samples=np.zeros(1280, dtype=np.int16),
                sample_rate=16000, timestamp=0.0, sequence=i)).detected
            for i in sequences]


def test_two_high_frames():
    assert run([.99, .99]) == [False, True]


def test_low_score_resets_confirmation():
    assert run([.99, .5, .99, .99]) == [False, False, False, True]


def test_discontinuity_resets_confirmation():
    assert run([.99, .99, .99], [0, 2, 3]) == [False, False, True]


def test_cooldown_clears_confirmation():
    assert run([.99]*5, times=[0, .08, .16, 2.1, 2.18]) == [False, True, False, False, True]
