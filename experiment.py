from aurix.audio.recorder import AudioRecorder
from aurix.speech.recognizer import SpeechRecognitionEngine

from aurix.core.exceptions import (
    AudioError,
    SpeechRecognitionError
)


engine = SpeechRecognitionEngine()

recorder = AudioRecorder(sample_rate=16000)

print("AURIX Speech Recognition Engine")
print("Model loaded:", engine.is_loaded)


while True:

    command = input(
        "\nPress Enter to speak or type exit: "
    ).strip().lower()

    if command == "exit":
        break

    try:

        print("Listening for 5 seconds...")

        recording = recorder.record(5)

        result = engine.transcribe(recording)

        print("\n" + "=" * 45)
        print("TRANSCRIPTION REPORT")
        print("=" * 45)

        print("Model loaded:", engine.is_loaded)
        print("Text:", result.text)
        print("Language:", result.language)
        print("Silent:", result.is_silent)
        print("Has text:", result.has_text)

        print(
            f"Audio duration: "
            f"{result.audio_duration:.2f}s"
        )

        print(
            f"Inference time: "
            f"{result.inference_time:.2f}s"
        )

        print(
            f"RTF: "
            f"{result.real_time_factor:.3f}"
        )

        print("Realtime:", result.is_realtime)

    except (
        AudioError,
        SpeechRecognitionError,
        ValueError
    ) as error:

        print("Error:", error)