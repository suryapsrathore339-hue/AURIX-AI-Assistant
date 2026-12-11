# AURIX — Autonomous Unified Response and Intelligence eXecutive

![Version](https://img.shields.io/badge/version-0.7.2-blue)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)
![Tests](https://img.shields.io/badge/tests-251%20passed-brightgreen)
![Status](https://img.shields.io/badge/status-active%20development-orange)

## Overview

AURIX (Autonomous Unified Response and Intelligence eXecutive) is a modular, intelligent desktop assistant designed to provide natural voice interaction, system monitoring, secure command execution and contextual assistance.

The project aims to develop a hybrid AI assistant that combines local processing, machine learning, speech intelligence and desktop automation while maintaining user privacy and system security.

AURIX is being developed incrementally, with an emphasis on modular software architecture, reliability, computational efficiency and extensibility.

**Current Version:** 0.7.2 — Enhanced Audio Intelligence

## Project Objectives

- Develop an intelligent and interactive personal desktop assistant.
- Enable natural voice-based human-computer interaction.
- Implement custom wake word detection.
- Support English, Hindi and Hinglish interaction.
- Integrate classical machine learning for intent classification.
- Enable secure desktop and application automation.
- Develop contextual memory and personalized responses.
- Minimize dependence on external cloud services.
- Maintain a scalable and testable software architecture.

## Current Features

### 1. Core Assistant Engine

- Modular command processing architecture.
- Command registration and routing.
- Command aliases and normalization.
- Structured exception handling.
- Configurable assistant personality.
- Interactive terminal interface.
- Graceful application shutdown.

### 2. System Monitoring

AURIX provides real-time access to system information, including:

- CPU utilization.
- RAM utilization.
- Battery status.
- Disk usage.
- Available storage.
- System information.
- System uptime.
- Current date and time.

### 3. Security Architecture

- Centralized security manager.
- Permission-based command execution.
- Explicit confirmation for sensitive operations.
- Restricted command protection.
- Input validation.
- Command allowlisting.
- Secure environment configuration.
- Local processing of sensitive information.

### 4. Audio Processing

- Microphone device discovery.
- Configurable audio recording.
- Mono audio processing.
- Audio resampling.
- DC offset removal.
- Silence detection.
- Audio stream management.
- Audio discontinuity detection.
- Bounded audio buffering.
- Real-time microphone monitoring.

### 5. Speech Recognition

AURIX uses OpenAI Whisper for local speech-to-text processing.

Current capabilities include:

- Offline speech recognition.
- Automatic language detection.
- Multilingual transcription.
- CPU-based inference.
- Configurable speech model selection.
- Real-time factor measurement.
- Silence-aware transcription.
- Experimental context-conditioned recognition.

The default speech recognition model is Whisper Base.

### 6. Text-to-Speech

AURIX supports both offline and online speech synthesis.

**Offline Speech Synthesis**

- Native Windows SAPI5 integration.
- Female voice preference.
- Configurable speech rate and volume.
- Local speech generation.
- No internet connection required.

**Online Speech Synthesis**

- Microsoft Edge neural voices.
- English and Hindi voice configurations.
- Explicit user authorization.
- Automatic offline fallback.
- Protection of sensitive response content.

### 7. Custom Wake Word Intelligence

AURIX implements a custom-trained wake word detection model for the activation phrase:

**Hey AURIX**

The wake word model was developed using synthetic speech generation, audio augmentation, hard-negative training, natural background audio features and neural network optimization.

The trained model is exported to ONNX for efficient local inference through openWakeWord.

| Parameter | Configuration |
|---|---|
| Wake phrase | Hey AURIX |
| Model architecture | Deep Neural Network |
| Model version | 3.0.0 |
| Inference framework | ONNX Runtime |
| Sample rate | 16,000 Hz |
| Audio chunk size | 1,280 samples |
| Frame duration | 80 ms |
| Detection threshold | 0.97 |
| Confirmation frames | 2 |
| Cooldown | 2 seconds |
| Model size | Approximately 404 KiB |

#### Wake Word Development Results

| Metric | Result |
|---|---:|
| Synthetic streaming recall | 91.50% |
| Synthetic negative activations | 0/200 |
| Estimated natural-background false activations | 0.187/hour |
| Observed live diagnostic peak score | 0.999797 |

These results were obtained during development and calibration. They do not represent independently verified real-world performance.

### 8. Continuous Voice Interaction

- Wake word-based activation.
- Continuous microphone monitoring.
- Multi-turn voice conversations.
- Configurable conversation timeout.
- Automatic standby mode.
- Spoken conversation termination.
- Conversation state management.
- Microphone stream cleanup.
- Voice and terminal interaction modes.

The conversation engine uses a finite state machine to manage transitions between idle, standby, listening, processing, speaking and error states.

### 9. Enhanced Audio Intelligence

Introduced in version 0.7.2.

#### Context-Conditioned Speech Recognition

Technical vocabulary conditioning assists Whisper in recognizing system-related terminology, including CPU, GPU, RAM, battery, storage and system information.

#### Command Recovery Engine

A rule-based recovery module identifies potential system commands from partially recognized speech.

The recovery mechanism incorporates:

- Keyword-based intent identification.
- Context-aware command matching.
- Negation filtering.
- Ambiguous intent rejection.
- Restricted command filtering.
- Read-only command recovery.
- Clarification before recovered command execution.

The recovery engine does not bypass the existing security architecture.

Both context conditioning and command recovery are experimental and disabled by default.

## Preliminary Performance Benchmarks

Speech recognition experiments were conducted using a small development dataset containing system-related voice commands.

| Metric | Baseline | Context-Conditioned |
|---|---:|---:|
| Word Error Rate | 48.89% | 35.00% |
| Average inference time | 1.51 s | 0.82 s |

Observed improvements:

- Relative Word Error Rate reduction: 28.41%.
- Observed inference time reduction: 45.70%.

These preliminary measurements require independent validation. Inference timing may also be affected by model warm-up and evaluation order.

Audio backend experiments were conducted using Windows MME and WASAPI. MME was retained based on the observed development results.

## System Architecture

```text
                    USER
                      |
          +-----------+-----------+
          |                       |
      Text Input              Voice Input
          |                       |
          |                Wake Word Detection
          |                       |
          |                 Audio Processing
          |                       |
          |                Whisper Recognition
          |                       |
          +-----------+-----------+
                      |
              Command Processing
                      |
          Experimental Command Recovery
                      |
               Security Manager
                      |
                Command Router
                      |
              Registered Handlers
                      |
               Response Controller
                      |
          +-----------+-----------+
          |                       |
      Text Output            Voice Output
```

Recovered commands require clarification rather than unrestricted automatic execution.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.12 |
| Speech recognition | OpenAI Whisper |
| Wake word detection | openWakeWord |
| Model inference | ONNX Runtime |
| Neural network training | PyTorch |
| Audio capture | SoundDevice |
| Audio processing | NumPy, SciPy |
| Offline speech synthesis | Windows SAPI5, PyWin32 |
| Online speech synthesis | Edge TTS |
| Audio playback | Pygame |
| System monitoring | psutil |
| Terminal interface | Rich |
| Configuration | python-dotenv |
| Testing | pytest |
| Version control | Git and GitHub |

### Planned Technologies

- scikit-learn for classical machine learning.
- SQLite for persistent contextual memory.
- PySide6 for graphical user interfaces.
- Desktop automation libraries.
- Optional external intelligence services.

## Project Structure

```text
AURIX/
|
|-- aurix/
|   |-- audio/
|   |-- automation/
|   |-- conversation/
|   |-- core/
|   |-- handlers/
|   |-- personality/
|   |-- speech/
|   |   |-- controller.py
|   |   |-- recognizer.py
|   |   |-- models.py
|   |   |-- recovery.py
|   |-- tts/
|   |-- wakeword/
|   |-- config.py
|
|-- models/
|   |-- wakeword/
|       |-- hey_aurix.onnx
|       |-- hey_aurix.json
|
|-- tests/
|-- logs/
|-- main.py
|-- requirements.txt
|-- README.md
|-- .env.example
|-- .gitignore
```

Model artifacts, environment secrets, logs and local recordings are excluded from version control.

## Installation

### Prerequisites

- Windows 10 or Windows 11.
- Python 3.12.
- Git.
- Working microphone.
- Audio output device.
- Internet connection for initial dependency and model downloads.

### Clone the Repository

```bash
git clone https://github.com/suryapsrathore339-hue/AURIX-AI-Assistant.git
cd AURIX-AI-Assistant
```

### Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.venv\Scripts\Activate.ps1
```

### Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
```

### Configure Environment Variables

```powershell
Copy-Item .env.example .env
```

Edit the `.env` file according to your requirements.

### Configure the Custom Wake Word Model

Place the trained model and its metadata in:

```text
models/wakeword/hey_aurix.onnx
models/wakeword/hey_aurix.json
```

The custom wake word model is currently maintained as a separate local artifact and is not bundled with the public source repository.

Wake word monitoring requires this model. Terminal-based functionality can be used without enabling wake word detection.

### Run AURIX

```powershell
python main.py
```

## Available Commands

### System Commands

| Command | Description |
|---|---|
| cpu | Display CPU utilization |
| ram | Display RAM utilization |
| battery | Display battery information |
| disk | Display storage information |
| system status | Display system information |
| uptime | Display system uptime |
| time | Display current time |
| date | Display current date |

### General Commands

| Command | Description |
|---|---|
| hello | Interact with AURIX |
| who are you | Display assistant identity |
| help | Display available commands |
| version | Display current version |
| exit | Close AURIX |

### Voice Input

| Command | Description |
|---|---|
| /voice | Record and recognize a spoken command |

### Wake Word Controls

| Command | Description |
|---|---|
| /wake on | Enable continuous wake word monitoring |
| /wake off | Disable wake word monitoring |
| /wake status | Display wake word configuration |

During an active voice conversation, the user can say:

- Stop listening.
- Go to sleep.
- Standby.
- Goodbye.

### Text-to-Speech Controls

| Command | Description |
|---|---|
| /tts on | Enable voice output |
| /tts off | Disable voice output |
| /tts online | Enable online neural speech synthesis |
| /tts offline | Enable local speech synthesis |
| /tts status | Display speech configuration |
| /tts test | Test voice output |

## Configuration

AURIX supports environment-based configuration.

```env
AURIX_NAME=AURIX
AURIX_USER_TITLE=Sir
AURIX_ENV=development
AURIX_DEBUG=false
AURIX_LOG_LEVEL=INFO
AURIX_LOG_DIR=logs
AURIX_LANGUAGE=en-IN
AURIX_VOICE_GENDER=female
AURIX_PERSONALITY=witty
AURIX_WAKE_WORD="Hey Aurix"

AURIX_TTS_ENABLED=true
AURIX_TTS_ONLINE_ENABLED=false
AURIX_TTS_FALLBACK_ENABLED=true

AURIX_SPEECH_CONTEXT_ENABLED=false
AURIX_SPEECH_RECOVERY_ENABLED=false
```

### Enable Experimental Speech Intelligence

```powershell
$env:AURIX_SPEECH_CONTEXT_ENABLED="true"
$env:AURIX_SPEECH_RECOVERY_ENABLED="true"

python main.py
```

Context-conditioned recognition currently focuses on English technical commands. Disable it when evaluating automatic multilingual recognition.

## Testing

AURIX follows a modular testing approach using pytest.

Run the complete test suite:

```powershell
python -m pytest -q
```

Current regression test result:

```text
251 passed
```

### Test Coverage Areas

- Core assistant functionality.
- Command registration and routing.
- Security and permission management.
- Configuration validation.
- System monitoring.
- Audio recording and processing.
- Speech recognition.
- Text-to-speech.
- Wake word detection.
- Audio stream management.
- Conversation state management.
- Experimental command recovery.
- Error handling and recovery.

### Test Suite Progression

| Development milestone | Passing tests |
|---|---:|
| Initial assistant | 10 |
| Core command engine | 37 |
| Audio processing | 111 |
| Speech recognition | 143 |
| Continuous voice interaction | 220 |
| Custom wake word integration | 227 |
| Enhanced audio intelligence | 251 |

## Privacy and Security

AURIX is designed with a local-first approach.

- Wake word detection is performed locally.
- Speech recognition is performed locally.
- Offline speech synthesis is available.
- Online speech synthesis requires authorization.
- Sensitive responses are protected from external transmission.
- Sensitive commands require explicit confirmation.
- Restricted operations are blocked.
- Audio recordings are not persistently stored by default.
- Credentials and environment secrets are excluded from Git.

Future automation capabilities will continue to follow permission-based execution and least-privilege principles.

## Development Roadmap

| Milestone | Status |
|---|---|
| Core assistant engine | Completed |
| System monitoring | Completed |
| Security architecture | Completed |
| Audio processing | Completed |
| Offline speech recognition | Completed |
| Text-to-speech integration | Completed |
| Continuous voice interaction | Completed |
| Custom wake word model | Implemented |
| Enhanced audio intelligence | Experimental |
| Classical ML intent classification | Planned |
| Multilingual intent intelligence | Planned |
| Entity extraction | Planned |
| Contextual conversation intelligence | Planned |
| Desktop application automation | Planned |
| File and directory management | Planned |
| Browser automation | Planned |
| Persistent contextual memory | Planned |
| Proactive recommendations | Planned |
| Graphical user interface | Planned |
| Animated assistant interface | Planned |
| Final optimization and deployment | Planned |

## Version History

### v0.7.2 — Enhanced Audio Intelligence

- Experimental context-conditioned Whisper recognition.
- Rule-based command recovery.
- Clarification-based recovery responses.
- Configurable experimental feature flags.
- Audio backend performance evaluation.
- Extended speech intelligence tests.
- 251 passing unit tests.

### v0.7.1 — Custom Wake Word Intelligence

- Custom Hey AURIX wake word model.
- ONNX-based local inference.
- Consecutive-frame confirmation.
- Optimized wake word threshold.
- Native Windows SAPI5 speech synthesis.
- 227 passing unit tests.

### v0.7.0 — Continuous Voice Interaction

- Wake word monitoring.
- Multi-turn conversations.
- Conversation state management.
- Automatic standby mode.
- 220 passing unit tests.

### v0.5.0 — Speech Recognition

- Local Whisper integration.
- Multilingual transcription.
- Silence-aware speech recognition.
- Speech recognition performance metrics.
- 143 passing unit tests.

### v0.4.0 — Audio Processing

- Microphone recording.
- Audio device management.
- Audio preprocessing.
- Resampling and silence detection.
- 111 passing unit tests.

### v0.3.0 — Security and Configuration

- Permission-based command execution.
- Centralized configuration.
- Environment management.
- Structured application logging.

### v0.2.0 — Core Command Architecture

- Modular command registry.
- Command aliases.
- Structured command handlers.
- Expanded system monitoring.
- 37 passing unit tests.

### v0.1.0 — Initial Release

- Interactive terminal assistant.
- Basic personality engine.
- System information commands.
- Initial modular architecture.
- 10 passing unit tests.

## Known Limitations

- Wake word accuracy varies with pronunciation, microphone quality and background noise.
- The custom wake word model requires further independent real-world evaluation.
- Speech recognition may misinterpret short technical commands.
- Context-conditioned recognition remains experimental.
- Hindi and Hinglish intent classification is not yet fully implemented.
- The custom wake word model is not currently distributed with the repository.
- Desktop automation and persistent contextual memory are under development.
- The current application primarily targets Windows.

## Author

**Kunwar Surya Pratap Singh Rathore**

B.Tech — Smart Manufacturing (2025–2029)

PDPM Indian Institute of Information Technology, Design and Manufacturing, Jabalpur

Areas of interest:

- Artificial Intelligence and Machine Learning
- Deep Learning
- Intelligent Systems
- Robotics
- Software Engineering
- Open Source Development

GitHub: https://github.com/suryapsrathore339-hue

## Project Status

AURIX is an actively developed personal AI assistant and engineering research project.

The project is being built through incremental development, experimental evaluation, systematic testing and continuous architectural improvement.

The long-term objective is to develop a secure, efficient, context-aware and intelligent desktop assistant capable of meaningful human-computer interaction.

---

**AURIX — Intelligence engineered for interaction.**