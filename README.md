# AURIX — AI Desktop Assistant

Autonomous Unified Response and Intelligence eXecutive

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Version](https://img.shields.io/badge/Version-0.5.0-orange)
![Tests](https://img.shields.io/badge/Tests-143%20Passed-brightgreen)
![Platform](https://img.shields.io/badge/Platform-Windows-blue)
![Status](https://img.shields.io/badge/Status-Active%20Development-green)

## Overview

AURIX is a modular desktop assistant developed in Python, designed to combine speech recognition, machine learning, system monitoring and desktop automation.

The project focuses on building a personalized assistant capable of interacting through English, Hindi and Hinglish while supporting local and online processing.

Development follows an incremental approach with an emphasis on modular architecture, security, maintainability and automated testing.

## Current Release — v0.5.0

The current release introduces local speech recognition and voice-controlled command execution using OpenAI Whisper and PyTorch.

- Local speech-to-text inference.
- Multilingual transcription.
- Automatic language detection.
- Audio resampling using SciPy.
- Lazy model initialization.
- Push-to-talk voice activation.
- Transcription normalization.
- Inference latency and Real-Time Factor measurement.
- Security-aware command execution.
- 143 passing automated tests.

End-to-end voice-controlled battery monitoring has been successfully verified.

## Features

### Core Assistant

- Modular command registry.
- Command aliases and normalization.
- Category-based command organization.
- Extensible command handlers.
- Structured exception handling.
- Interactive terminal interface.

### System Monitoring

- CPU utilization.
- RAM utilization.
- Battery percentage and charging status.
- Disk utilization.
- System information.
- System uptime.
- Current date and time.

### Personality Engine

- Time-based greetings.
- Configurable personality settings.
- Personalized user addressing.
- Humorous responses.
- Unknown-command handling.
- Personalized farewell messages.

### Security

- Permission-based command execution.
- Action allowlisting.
- Explicit confirmation for sensitive operations.
- Restricted action prevention.
- Input validation.
- Environment-based configuration.
- Structured application logging.

### Audio Processing

- Microphone device detection.
- Audio recording and device validation.
- Mono audio processing.
- Float32 audio representation.
- Peak and RMS amplitude calculation.
- Decibel Full Scale (dBFS) calculation.
- DC offset removal.
- Audio normalization.
- Clipping detection.
- Frame-based silence detection.
- Silence trimming.
- WAV file management.
- Polyphase audio resampling.

### Speech Recognition

- OpenAI Whisper Base integration.
- CPU-based PyTorch inference.
- Automatic language detection.
- Lazy model loading.
- Model reuse across commands.
- Silence-aware inference.
- Transcription metadata.
- Real-Time Factor calculation.
- Dependency injection.
- Speech recognition exception handling.

### Voice Interaction

- Push-to-talk activation using `/voice`.
- On-demand microphone recording.
- Automatic transcription normalization.
- Integration with the command registry.
- Permission-aware command execution.
- Text input fallback.
- Local audio processing without automatic recording storage.

## System Architecture

```text
                  User
                    |
          +---------+---------+
          |                   |
      Text Input          Voice Input
          |                   |
          |            Audio Recorder
          |                   |
          |            Audio Resampling
          |                   |
          |            Audio Processing
          |                   |
          |            Silence Detection
          |                   |
          |              Whisper STT
          |                   |
          +---------+---------+
                    |
            Input Normalization
                    |
             AURIX Core Engine
                    |
             Command Registry
                    |
             Security Manager
                    |
             Command Handlers
                    |
              Response Engine
                    |
              Terminal Output
```

The architecture separates audio processing, speech recognition, command execution and security into independent modules.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core development |
| PyTorch | Speech model inference |
| OpenAI Whisper | Speech recognition |
| NumPy | Numerical audio processing |
| SciPy | Digital signal processing |
| SoundDevice | Microphone recording |
| Psutil | System monitoring |
| Rich | Terminal interface |
| Python-dotenv | Environment configuration |
| Dataclasses | Structured data models |
| Pytest | Automated testing |
| Unittest.mock | Dependency mocking |
| Git | Version control |

### Planned Technologies

| Technology | Application |
|---|---|
| Edge TTS | Voice synthesis |
| Scikit-learn | Intent classification |
| TF-IDF | Text feature extraction |
| Logistic Regression / SVM | Intent prediction |
| OpenWakeWord | Wake word detection |
| SQLite | Persistent memory |
| PyAutoGUI | Desktop automation |
| PyWin32 | Windows integration |
| PySide6 | Graphical interface |
| FastAPI | Optional API integration |

## Project Structure

```text
AURIX/
├── aurix/
│   ├── __init__.py
│   ├── config.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── assistant.py
│   │   ├── command.py
│   │   ├── router.py
│   │   ├── security.py
│   │   ├── exceptions.py
│   │   └── logger.py
│   │
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── personality.py
│   │   ├── system.py
│   │   └── utility.py
│   │
│   ├── personality/
│   │   ├── __init__.py
│   │   └── responses.py
│   │
│   ├── automation/
│   │   ├── __init__.py
│   │   └── system.py
│   │
│   ├── audio/
│   │   ├── __init__.py
│   │   ├── devices.py
│   │   ├── recorder.py
│   │   ├── processor.py
│   │   ├── silence.py
│   │   ├── wav_io.py
│   │   └── resampler.py
│   │
│   └── speech/
│       ├── __init__.py
│       ├── models.py
│       ├── recognizer.py
│       └── controller.py
│
├── tests/
│   ├── test_assistant.py
│   ├── test_router.py
│   ├── test_config.py
│   ├── test_security.py
│   ├── test_logger.py
│   ├── test_audio_devices.py
│   ├── test_audio_recorder.py
│   ├── test_audio_processor.py
│   ├── test_silence.py
│   ├── test_wav_io.py
│   ├── test_resampler.py
│   ├── test_speech_models.py
│   ├── test_recognizer.py
│   └── test_voice_controller.py
│
├── .env.example
├── .gitignore
├── requirements.txt
├── main.py
└── README.md
```

## Installation

### Prerequisites

- Python 3.12
- Git
- Windows 10 or Windows 11
- Working microphone
- Internet connection for the initial model download

### Clone the repository

```bash
git clone https://github.com/suryapsrathore339-hue/AURIX-AI-Assistant.git
cd AURIX-AI-Assistant
```

### Create a virtual environment

```powershell
py -3.12 -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

If activation is restricted, the virtual environment's Python executable can be used directly.

### Install dependencies

```powershell
python -m pip install --upgrade pip
```

Install CPU-based PyTorch:

```powershell
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
```

Install the remaining dependencies:

```powershell
python -m pip install -r requirements.txt
```

Verify dependency compatibility:

```powershell
python -m pip check
```

### Configure environment variables

```powershell
Copy-Item .env.example .env
```

Example configuration:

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
AURIX_API_KEY=
```

Voice gender and wake word settings are reserved for future releases.

### Run the application

```powershell
python main.py
```

## Available Commands

| Command | Description |
|---|---|
| `hello` | Greet the assistant |
| `who are you` | Display assistant identity |
| `cpu` | Display CPU utilization |
| `ram` | Display memory utilization |
| `battery` | Display battery status |
| `disk` | Display storage utilization |
| `system status` | Display system information |
| `time` | Display current time |
| `date` | Display current date |
| `uptime` | Display system uptime |
| `help` | Display available commands |
| `version` | Display assistant version |
| `/voice` | Activate voice input |
| `exit` | Close the application |

Alternative command aliases are supported.

## Voice Interaction

Start the application:

```powershell
python main.py
```

Enter `/voice` to activate microphone recording and speak a supported command.

Example:

```text
AURIX
Version: 0.5.0
Text and Voice Interface
Security: Enabled

Good evening, Sir.

You > /voice

Listening for 5 seconds...

Recognized: Battery status.
Language: en

AURIX > Battery is at 78%.

You >
```

The battery percentage is illustrative and depends on the current device.

### Supported Spoken Commands

- Battery status
- CPU usage
- RAM usage
- System status
- What is the time
- Current date
- Hello

The current command interpreter uses registered commands and aliases. General natural-language intent classification is planned for future releases.

## Speech Recognition

AURIX uses the multilingual Whisper Base model for local speech recognition.

| Parameter | Configuration |
|---|---|
| Model | Whisper Base |
| Parameters | Approximately 74 million |
| Backend | PyTorch |
| Default device | CPU |
| Precision | FP32 |
| CPU threads | 4 |
| Model input sample rate | 16,000 Hz |
| Audio channels | Mono |
| Audio representation | Float32 |
| Recording duration | 5 seconds |
| Language detection | Automatic |
| Model initialization | Lazy loading |
| Inference mode | Local |

The model is downloaded during its first initialization and reused for subsequent commands.

### Audio Processing Pipeline

```text
Microphone
    |
Raw Audio
    |
Sample Rate Conversion
    |
DC Offset Removal
    |
Frame-Based Silence Detection
    |
Whisper Speech Recognition
    |
Transcription Result
    |
Command Normalization
    |
Command Execution
```

Silent recordings are filtered before model inference to reduce unnecessary computation.

### Real-Time Factor

Real-Time Factor (RTF) is used to measure inference performance.

```text
RTF = Inference Time / Audio Duration
```

For example:

```text
Audio duration = 5 seconds
Inference time = 2 seconds

RTF = 2 / 5 = 0.4
```

- RTF < 1: Inference is faster than the audio duration.
- RTF = 1: Inference time equals the audio duration.
- RTF > 1: Inference is slower than the audio duration.

The metric excludes recording time, preprocessing and initial model loading.

The current implementation uses fixed-duration recordings rather than continuous streaming recognition.

## Multilingual Support

| Capability | Status |
|---|---|
| English speech transcription | Supported |
| Hindi speech transcription | Supported by model |
| Hinglish speech transcription | Experimental |
| English command execution | Implemented |
| Hindi intent classification | Planned |
| Hinglish intent classification | Planned |
| Multilingual voice responses | Planned |
| Continuous conversation | Planned |

English voice-controlled battery monitoring has been manually verified. Broader multilingual accuracy testing remains pending.

## Testing

The project uses pytest for automated testing and unittest.mock for dependency isolation.

Run the complete test suite:

```powershell
python -m pytest -q
```

Run tests with detailed output:

```powershell
python -m pytest -v
```

### Current Test Results

```text
143 passed
```

### Test Distribution

| Module | Tests |
|---|---:|
| Assistant engine | 20 |
| Command router | 17 |
| Configuration | 10 |
| Security | 15 |
| Logging | 5 |
| Audio devices | 8 |
| Audio recording | 8 |
| Audio processing | 12 |
| Silence detection | 8 |
| WAV file management | 8 |
| Audio resampling | 10 |
| Speech data models | 5 |
| Speech recognition engine | 10 |
| Voice controller | 7 |
| **Total** | **143** |

Testing includes input validation, exception handling, permission checks, audio processing, model initialization and voice controller behavior.

Mock-based speech recognition tests do not require loading Whisper or accessing a physical microphone.

All 143 automated tests currently pass. This does not imply complete source-code coverage or perfect speech recognition accuracy.

## Security and Privacy

AURIX implements application-level security through a centralized permission management system.

- Commands are evaluated before execution.
- Sensitive operations require explicit confirmation.
- Restricted operations are denied.
- Voice commands follow the same authorization mechanism as typed commands.
- Arbitrary recognized speech is not directly executed as system code.
- Microphone recording is activated only on request.
- Speech inference is performed locally.
- Audio recordings are not automatically saved.
- Environment variables are used for private configuration.

Speech recognition is not used as biometric authentication.

The following files and directories are excluded from version control:

```text
.env
.venv/
logs/
recordings/
models/
__pycache__/
.pytest_cache/
*.wav
*.mp3
*.log
*.joblib
*.pkl
*.db
*.sqlite3
```

The permission system is application-level protection and does not replace operating system security controls.

## Windows Compatibility

During development, Faster-Whisper encountered a Windows Application Control restriction affecting the CTranslate2 native library.

The speech recognition backend was changed to original OpenAI Whisper with CPU-based PyTorch inference to maintain compatibility without weakening operating system security.

### Troubleshooting

To inspect available audio devices:

```powershell
python -m sounddevice
```

If microphone recording fails, verify that a valid input device is available and Windows microphone permissions are enabled.

To check dependency compatibility:

```powershell
python -m pip check
```

The initial Whisper model download requires internet connectivity. Subsequent inference can operate locally using the cached model.

## Development Progress

| Day | Milestone | Version | Tests |
|---|---|---|---:|
| 1 | Basic assistant and system monitoring | v0.1.0 | 10 |
| 2 | Modular command engine | v0.2.0 | 37 |
| 3 | Security, configuration and logging | v0.3.0 | 67 |
| 4 | Microphone and audio processing | v0.4.0 | 111 |
| 5 | Speech recognition and voice interaction | v0.5.0 | 143 |

## Development Roadmap

### Phase 1 — Foundation and Speech Interface

- [x] Day 1 — Basic assistant and environment setup
- [x] Day 2 — Modular command registry
- [x] Day 3 — Security, configuration and logging
- [x] Day 4 — Microphone and audio processing
- [x] Day 5 — Speech recognition and voice interaction
- [ ] Day 6 — Text-to-speech and female voice integration
- [ ] Day 7 — Wake word and conversational interaction

### Phase 2 — Machine Learning

- [ ] Day 8 — Multilingual intent dataset
- [ ] Day 9 — Classical machine learning intent classifier
- [ ] Day 10 — Entity extraction and confidence scoring
- [ ] Day 11 — Hybrid intelligence and contextual understanding

### Phase 3 — Desktop Automation

- [ ] Day 12 — Application and window management
- [ ] Day 13 — File and folder operations
- [ ] Day 14 — System control and automation
- [ ] Day 15 — Browser and hardware interaction

### Phase 4 — Memory and Personalization

- [ ] Day 16 — Persistent contextual memory
- [ ] Day 17 — Personality and humor
- [ ] Day 18 — Proactive recommendations

### Phase 5 — Graphical Interface

- [ ] Day 19 — Desktop graphical interface
- [ ] Day 20 — Animated assistant core and voice visualization
- [ ] Day 21 — System integration

### Phase 6 — Release Preparation

- [ ] Day 22 — Testing and security review
- [ ] Day 23 — Performance optimization
- [ ] Day 24 — Documentation, demonstration and final release

## Project Objectives

The long-term objectives of AURIX include:

- Natural multilingual conversations.
- Female voice responses.
- English, Hindi and Hinglish interaction.
- Context-aware assistance.
- Secure desktop automation.
- Persistent personalized memory.
- Proactive suggestions.
- Hybrid online and offline processing.
- Graphical desktop interaction.
- Classical machine learning-based intent classification.

## Current Limitations

- Voice activation requires the `/voice` command.
- Text-to-speech is not yet implemented.
- Wake word detection is not available.
- Command interpretation remains primarily rule-based.
- Hindi and Hinglish intent classification is pending.
- Speech recognition accuracy depends on microphone quality and environmental noise.
- CPU inference may introduce noticeable latency.
- Desktop automation capabilities remain limited.
- Persistent memory and online intelligence are planned features.

## Version History

### v0.5.0 — Speech Recognition and Voice Interaction

December 7, 2026

- Whisper Base integration.
- Local PyTorch inference.
- Audio resampling.
- Reusable speech recognition engine.
- Voice controller.
- Push-to-talk interface.
- Transcription normalization.
- Inference performance metrics.
- 143 passing automated tests.

### v0.4.0 — Digital Audio Processing

- Microphone device management.
- Audio recording.
- Audio statistics.
- Silence detection.
- WAV file management.

### v0.3.0 — Security and Reliability

- Permission management.
- Action allowlisting.
- Environment configuration.
- Structured logging.
- Custom exceptions.

### v0.2.0 — Modular Assistant Engine

- Command registry.
- Command categories and aliases.
- Modular command handlers.
- Expanded automated testing.

### v0.1.0 — Initial Foundation

- Terminal-based assistant.
- System monitoring.
- Personality engine.
- Date and time utilities.
- Initial project architecture.

## Author

**Kunwar Surya Pratap Singh Rathore**

B.Tech, Smart Manufacturing  
PDPM Indian Institute of Information Technology, Design and Manufacturing, Jabalpur

Areas of interest: Artificial Intelligence, Machine Learning, Software Engineering, Robotics and Open Source Development.

GitHub: [suryapsrathore339-hue](https://github.com/suryapsrathore339-hue)

## Contributions

The project is under active development. Feedback, bug reports and technical suggestions are welcome through GitHub Issues.