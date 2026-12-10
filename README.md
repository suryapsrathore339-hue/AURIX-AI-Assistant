# AURIX — Autonomous Unified Response and Intelligence eXecutive

![Version](https://img.shields.io/badge/version-0.7.1-blue)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Tests](https://img.shields.io/badge/tests-227%20passed-brightgreen)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)
![Status](https://img.shields.io/badge/status-Active%20Development-orange)

## Overview

AURIX is a personal AI-powered desktop assistant designed to provide intelligent, secure and natural human-computer interaction through text and voice.

The project combines machine learning, deep learning, speech recognition, speech synthesis, system monitoring and a modular software architecture to develop a hybrid online-offline intelligent assistant.

AURIX is being developed incrementally with an emphasis on security, reliability, maintainability and extensibility.

## Current Release — v0.7.1

This release introduces a custom-trained wake word neural network, replacing the previously used pretrained wake phrase.

### Release Highlights

- Custom "Hey AURIX" wake word detection.
- Deep neural network trained using synthetic speech and natural background audio features.
- ONNX-based local CPU inference.
- Two-frame temporal confirmation.
- Wake word cooldown and audio discontinuity handling.
- Native Windows SAPI5 speech synthesis.
- Female voice interaction.
- Multi-turn voice conversations.
- Automatic return to wake word standby.
- Explicit microphone activation consent.
- 227 passing automated tests.

## Features

### Core Intelligence

- Modular command processing engine.
- Rule-based command recognition.
- Configurable assistant personality.
- Witty and respectful responses.
- Structured exception handling.
- Centralized configuration management.
- Rotating application logs.

### System Monitoring

- CPU utilization.
- RAM utilization.
- Battery status.
- Storage information.
- System information.
- System uptime.
- Date and time.

### Speech Recognition

- Local speech recognition using OpenAI Whisper.
- Multilingual transcription capabilities.
- Audio resampling and preprocessing.
- Silence detection.
- Speech recognition performance monitoring.

### Speech Synthesis

- Native Windows SAPI5 offline speech synthesis.
- Female voice preference.
- Optional Edge TTS neural speech synthesis.
- English and Hindi online voice configurations.
- Offline fallback mechanism.
- Privacy-aware speech routing.

### Custom Wake Word Detection

AURIX uses a custom-trained deep neural network integrated with the openWakeWord audio feature extraction framework.

| Parameter | Specification |
|---|---|
| Wake phrase | Hey AURIX |
| Model architecture | Deep Neural Network |
| Model iteration | V3 |
| Trainable parameters | 102,849 |
| Inference format | ONNX |
| Model size | Approximately 404 KiB |
| Sample rate | 16,000 Hz |
| Audio chunk duration | 80 ms |
| Detection threshold | 0.97 |
| Confirmation frames | 2 |
| Cooldown | 2 seconds |
| Inference device | CPU |

### Wake Word Training

The custom wake word development process included:

- Synthetic positive speech generation.
- Synthetic negative speech generation.
- Hard negative phrase mining.
- Audio augmentation.
- Pretrained audio feature extraction.
- Natural background audio feature sampling.
- Three neural network training iterations.
- Threshold calibration.
- Temporal confirmation optimization.
- ONNX model export and numerical verification.
- Local microphone testing.

### Dataset Summary

| Dataset | Samples |
|---|---:|
| Positive training audio | 10,000 |
| Positive validation audio | 2,000 |
| Negative training audio | 20,000 |
| Negative validation audio | 4,000 |
| Hard negative training audio | 15,000 |
| Natural background training feature windows | 500,000 |

### Experimental Model Performance

| Metric | Result |
|---|---:|
| Synthetic streaming recall | 91.5% |
| Synthetic streaming negative tests | 0 false activations out of 200 |
| Estimated natural background false activations per hour | 0.187 |
| Natural background development evaluation | Approximately 10.7 hours |
| Observed local inference latency | Approximately 2–5 ms per chunk |

These results represent experimental development evaluations rather than independently validated production performance.

### Conversation Management

- Wake word activated conversations.
- Finite state machine-based conversation control.
- Multi-turn command execution.
- Conversation timeout management.
- Automatic standby transitions.
- Spoken monitoring termination.
- Microphone resource management.

## System Architecture

```mermaid
flowchart TD
    A[Microphone Input] --> B[Audio Streaming]
    B --> C[Audio Feature Extraction]
    C --> D[Custom ONNX Wake Word Model]
    D --> E[Temporal Confirmation]
    E --> F[Conversation Controller]
    F --> G[Whisper Speech Recognition]
    G --> H[Command Processing Engine]
    H --> I[Security Manager]
    I --> J[Command Handlers]
    J --> K[Personality and Response Engine]
    K --> L[Speech Synthesis]
    L --> M[Voice Output]
    M --> F
```

## Technology Stack

| Category | Technology |
|---|---|
| Programming language | Python |
| Deep learning | PyTorch |
| Machine learning | scikit-learn |
| Wake word framework | openWakeWord |
| Model deployment | ONNX Runtime |
| Speech recognition | OpenAI Whisper |
| Online speech synthesis | Edge TTS |
| Offline speech synthesis | Windows SAPI5 |
| Windows integration | PyWin32 |
| Audio processing | NumPy, SciPy |
| Microphone interface | SoundDevice |
| System monitoring | psutil |
| Terminal interface | Rich |
| Configuration | python-dotenv |
| Testing | pytest |
| Version control | Git and GitHub |

## Installation

Clone the repository:

```bash
git clone https://github.com/suryapsrathore339-hue/AURIX-AI-Assistant.git
cd AURIX-AI-Assistant
```

Create a virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Install CPU-compatible PyTorch if required:

```bash
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
```

Create the environment configuration:

```powershell
Copy-Item .env.example .env
```

Download the required openWakeWord feature extraction models:

```bash
python -c "from openwakeword.utils import download_models; download_models()"
```

### Custom Wake Word Model Setup

The custom-trained model is maintained separately from the source repository.

Place the exported model and its metadata in the following directory:

```text
models/
    wakeword/
        hey_aurix.onnx
        hey_aurix.json
```

The custom model artifacts are required for wake word functionality. Text-based interaction remains available without enabling wake word monitoring.

## Usage

Start AURIX:

```bash
python main.py
```

### General Commands

| Command | Description |
|---|---|
| hello | Greet the assistant |
| cpu | Display CPU utilization |
| ram | Display memory utilization |
| battery | Display battery status |
| disk | Display storage information |
| system status | Display system information |
| time | Display current time |
| date | Display current date |
| uptime | Display system uptime |
| help | Display available commands |
| version | Display current version |
| exit | Close AURIX |

### Voice Input

```text
/voice
```

### Wake Word Controls

| Command | Description |
|---|---|
| /wake on | Enable microphone monitoring |
| /wake off | Disable microphone monitoring |
| /wake status | Display wake word configuration |

After enabling monitoring and confirming consent, say:

```text
Hey AURIX
```

Wait for the assistant's greeting before speaking a command.

Say "go to sleep" to return to standby or "stop listening" to terminate microphone monitoring.

### Voice Output Controls

| Command | Description |
|---|---|
| /tts on | Enable speech output |
| /tts off | Disable speech output |
| /tts online | Enable permitted online synthesis |
| /tts offline | Enable offline synthesis |
| /tts status | Display speech configuration |
| /tts test | Test speech synthesis |

## Security and Privacy

AURIX follows a security-conscious architecture.

- Permission-based command execution.
- Explicit confirmation for sensitive operations.
- Restricted command protection.
- Explicit consent before continuous microphone monitoring.
- Local wake word inference.
- Local speech recognition.
- Privacy-aware online speech synthesis.
- Environment-based secret management.
- No automatic persistence of microphone recordings in the current voice pipeline.

## Testing

Run the automated test suite:

```bash
python -m pytest -q
```

Current regression testing status:

```text
227 passed
```

Testing covers configuration, command processing, security, system handlers, audio processing, speech recognition, speech synthesis, wake word detection and conversation management.

## Known Limitations

- Wake word detection may require repeated attempts under certain acoustic conditions.
- Background noise, including fan noise, can reduce speech recognition accuracy.
- Technical abbreviations may occasionally be transcribed incorrectly.
- Dedicated noise suppression and adaptive voice activity detection are not yet integrated.
- The custom wake word model remains experimental.
- Long-duration real-world false activation rates have not been independently established.
- Advanced desktop automation and machine learning-based intent classification remain under development.

## Development Roadmap

| Version | Milestone | Status |
|---|---|---|
| v0.1.0 | Initial assistant prototype | Completed |
| v0.2.0 | Modular command engine | Completed |
| v0.3.0 | Security, configuration and logging | Completed |
| v0.4.0 | Audio acquisition and preprocessing | Completed |
| v0.5.0 | Local speech recognition | Completed |
| v0.6.0 | Hybrid speech synthesis | Completed |
| v0.7.0 | Wake word and conversation management | Completed |
| v0.7.1 | Custom wake word neural network | Completed |
| v0.7.2 | Noise suppression and wake word optimization | Planned |
| v0.7.3 | Adaptive listening and transcription correction | Planned |
| v0.8.0 | Machine learning-based intent classification | Planned |
| v0.9.0 | Intelligent desktop automation | Planned |
| v1.0.0 | Integrated intelligent desktop assistant | Planned |

## Future Development

- Multilingual intent classification.
- Context-aware entity extraction.
- Personalized wake word recognition.
- Environmental noise suppression.
- Adaptive voice activity detection.
- Secure desktop automation.
- Application and window management.
- Contextual memory.
- Proactive intelligent suggestions.
- Hybrid reasoning architecture.
- Graphical user interface.

## Acknowledgements

AURIX utilizes technologies and resources from openWakeWord, OpenAI Whisper, PyTorch, ONNX Runtime, Piper and the Python open-source ecosystem.

## Author

**Kunwar Surya Pratap Singh Rathore**

B.Tech — Smart Manufacturing (2025–2029)

PDPM Indian Institute of Information Technology, Design and Manufacturing, Jabalpur

Research Interests: Artificial Intelligence, Machine Learning, Deep Learning and Intelligent Systems.

## Project Status

Active development — v0.7.1

AURIX is an experimental personal AI assistant developed for research, learning and practical intelligent system development.