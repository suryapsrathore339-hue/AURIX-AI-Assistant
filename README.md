# AURIX — AI Desktop Assistant

**Autonomous Unified Response and Intelligence eXecutive**

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Version](https://img.shields.io/badge/Version-0.6.0-blue)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)
![Status](https://img.shields.io/badge/Status-Active%20Development-green)
![Tests](https://img.shields.io/badge/Tests-180%20Passed-brightgreen)

## Overview

AURIX is a modular AI-powered desktop assistant developed in Python, designed to combine speech recognition, speech synthesis, machine learning, system monitoring, secure desktop automation and contextual intelligence within a unified architecture.

The project aims to develop a personalized desktop assistant capable of understanding natural language, executing authorized system operations, maintaining contextual memory and interacting with users through both text and voice.

AURIX follows a hybrid online-offline architecture with an emphasis on modularity, privacy, security, reliability and extensibility.

## Current Release — v0.6.0

This release introduces a hybrid text-to-speech subsystem and integrates speech synthesis with the existing speech recognition and command execution pipeline.

### Release Highlights

- Online neural speech synthesis using Edge TTS.
- Offline speech synthesis using pyttsx3 and Windows SAPI5.
- Configurable female voice selection.
- English and Hindi neural voice support.
- Experimental Hinglish speech synthesis.
- Automatic online-to-offline speech fallback.
- Privacy-aware speech backend selection.
- Complete speech-to-speech interaction pipeline.
- Runtime voice configuration commands.
- Configurable speech rate, pitch and volume.
- Asynchronous online speech generation.
- Network synthesis timeout handling.
- Temporary audio file management.
- Speech synthesis and playback performance metrics.
- Graceful degradation to text-only operation.
- Expanded automated test suite targeting 180 test cases.

## Features

### Core Assistant Engine

- Modular command execution architecture.
- Centralized command registry.
- Command alias resolution.
- Command categorization.
- Extensible command handlers.
- Input validation and normalization.
- Structured exception handling.
- Interactive terminal interface.
- Text and voice interaction.

### System Monitoring

- CPU utilization monitoring.
- RAM utilization monitoring.
- Battery status reporting.
- Disk usage monitoring.
- Operating system information.
- Processor information.
- System uptime tracking.
- Current date and time reporting.
- Consolidated system status reports.

### Personality Engine

- Time-dependent greetings.
- Personalized user addressing.
- Configurable assistant personality.
- Context-appropriate responses.
- Witty and humorous interactions.
- Unknown command handling.
- Personalized farewell messages.

### Security and Privacy

- Permission-based command execution.
- Explicit authorization for sensitive operations.
- Allowlist-based automation controls.
- Restricted command prevention.
- User confirmation mechanisms.
- Environment-based configuration.
- Structured application logging.
- Privacy-aware speech routing.
- Local speech recognition.
- Online speech synthesis disabled by default.
- No unrestricted execution of generated system commands.

### Digital Audio Processing

- Microphone device enumeration.
- Default input device detection.
- Audio recording and sample rate validation.
- Mono audio processing.
- Float32 audio representation.
- Peak amplitude calculation.
- Root mean square amplitude calculation.
- Decibel full-scale analysis.
- DC offset removal.
- Audio normalization.
- Clipping detection.
- Frame-based silence detection.
- Silence trimming.
- WAV file encoding and decoding.
- Polyphase audio resampling.
- Anti-aliasing during sample rate conversion.

### Speech Recognition

- OpenAI Whisper integration.
- Multilingual speech transcription.
- Local CPU-based inference.
- Automatic language detection.
- Lazy speech model initialization.
- Reusable speech recognition engine.
- Audio preprocessing and resampling.
- Silent recording detection.
- Transcription metadata.
- Inference latency measurement.
- Real-time factor calculation.
- Speech input normalization.
- On-demand microphone activation.

### Text-to-Speech

- Neural speech synthesis using Edge TTS.
- Offline speech synthesis using pyttsx3.
- Windows SAPI5 integration.
- Configurable female voice preference.
- English and Hindi neural voices.
- Language-based voice selection.
- Adjustable speech rate.
- Adjustable pitch and volume.
- Asynchronous audio generation.
- Configurable network timeout.
- MP3 audio playback using Pygame.
- Temporary audio file cleanup.
- Speech synthesis performance measurement.
- Lazy offline engine initialization.
- Reusable speech synthesis backends.

### Hybrid Voice Intelligence

- Online and offline speech backend management.
- Automatic offline fallback.
- Sensitive response protection.
- Runtime voice enable and disable controls.
- Runtime online and offline mode selection.
- Speech backend status reporting.
- Text-only fallback when speech synthesis fails.
- Unified text and audio response delivery.
- Speech-to-speech command interaction.

## System Architecture

```text
                         USER
                           |
             +-------------+-------------+
             |                           |
         Text Input                  Voice Input
             |                           |
             |                    Audio Recorder
             |                           |
             |                    Audio Resampling
             |                           |
             |                    Audio Processing
             |                           |
             |                    Silence Detection
             |                           |
             |                    Whisper STT
             |                           |
             +-------------+-------------+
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
                   Response Generation
                           |
                   Response Controller
                           |
             +-------------+-------------+
             |                           |
       Terminal Output               TTS Manager
                                         |
                              Privacy-Aware Routing
                                         |
                         +---------------+---------------+
                         |                               |
                    Online TTS                      Offline TTS
                     Edge TTS                         pyttsx3
                         |                               |
                    MP3 Playback                    Windows SAPI5
                         |                               |
                         +---------------+---------------+
                                         |
                                    Audio Output
```

If speech synthesis is unavailable, AURIX continues operating through its terminal interface.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Primary programming language |
| PyTorch | Speech recognition inference |
| OpenAI Whisper | Multilingual speech recognition |
| NumPy | Numerical and audio processing |
| SciPy | Digital signal processing and resampling |
| SoundDevice | Microphone recording |
| Edge TTS | Online neural speech synthesis |
| pyttsx3 | Offline speech synthesis |
| Windows SAPI5 | Local speech engine |
| Pygame | Audio playback |
| asyncio | Asynchronous speech generation |
| psutil | System resource monitoring |
| Rich | Interactive terminal interface |
| python-dotenv | Environment configuration |
| Dataclasses | Structured data models |
| ABC | Abstract backend interfaces |
| pytest | Automated testing |
| unittest.mock | Dependency mocking |
| Git and GitHub | Version control |

### Planned Technologies

| Technology | Intended Application |
|---|---|
| openWakeWord | Wake word detection |
| scikit-learn | Classical machine learning |
| TF-IDF | Text feature extraction |
| Logistic Regression | Intent classification |
| Support Vector Machines | Intent classification experiments |
| SQLite | Persistent contextual memory |
| PyAutoGUI | Desktop automation |
| PyWin32 | Windows system integration |
| PySide6 | Graphical user interface |
| FastAPI | Optional service interface |

## Project Structure

```text
AURIX/
│
├── aurix/
│   ├── __init__.py
│   ├── config.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── assistant.py
│   │   ├── command.py
│   │   ├── router.py
│   │   ├── exceptions.py
│   │   ├── logger.py
│   │   └── security.py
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
│   ├── speech/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── recognizer.py
│   │   └── controller.py
│   │
│   └── tts/
│       ├── __init__.py
│       ├── models.py
│       ├── base.py
│       ├── online.py
│       ├── offline.py
│       ├── player.py
│       ├── manager.py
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
│   ├── test_voice_controller.py
│   ├── test_tts_models.py
│   ├── test_tts_online.py
│   ├── test_tts_offline.py
│   ├── test_tts_manager.py
│   └── test_response_controller.py
│
├── main.py
├── requirements.txt
├── README.md
├── .env.example
└── .gitignore
```

## Installation

### Prerequisites

- Windows 10 or Windows 11.
- Python 3.12.
- Git.
- Functional microphone.
- Functional speakers or headphones.
- Internet connection for initial dependency and model downloads.
- Internet connection for optional online neural speech synthesis.

The current development environment uses Windows 11.

### Clone the Repository

```bash
git clone https://github.com/suryapsrathore339-hue/AURIX-AI-Assistant.git
cd AURIX-AI-Assistant
```

### Create a Virtual Environment

```powershell
py -3.12 -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install CPU-compatible PyTorch:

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

### Environment Configuration

Create the local environment configuration file:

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

AURIX_TTS_ENABLED=true
AURIX_TTS_ONLINE_ENABLED=false
AURIX_TTS_FALLBACK_ENABLED=true
AURIX_TTS_OFFLINE_VOICE=

AURIX_API_KEY=
```

Wake word activation and API-based intelligence are reserved for subsequent development stages.

### Run AURIX

```powershell
python main.py
```

If virtual environment activation is unavailable, use the environment's Python executable directly:

```powershell
.\.venv\Scripts\python.exe main.py
```

## Available Commands

### General Commands

| Command | Description |
|---|---|
| `hello` | Greet AURIX |
| `who are you` | Display assistant identity |
| `cpu` | Display CPU utilization |
| `ram` | Display memory utilization |
| `battery` | Display battery status |
| `disk` | Display disk utilization |
| `system status` | Display system information |
| `time` | Display current time |
| `date` | Display current date |
| `uptime` | Display system uptime |
| `help` | Display available commands |
| `version` | Display application version |
| `exit` | Terminate the application |

### Voice Interface Commands

| Command | Description |
|---|---|
| `/voice` | Activate microphone recording |
| `/tts on` | Enable spoken responses |
| `/tts off` | Disable spoken responses |
| `/tts online` | Enable online neural synthesis after confirmation |
| `/tts offline` | Switch to local speech synthesis |
| `/tts status` | Display current voice configuration |
| `/tts test` | Test speech synthesis |

### Supported Command Aliases

```text
Battery status
Battery level
CPU usage
Processor usage
RAM usage
Memory usage
System information
System report
What is the time
Current date
Hello
Hi
Hey
```

Command recognition currently relies on registered commands and aliases. General natural language intent classification is planned for future releases.

## Example Interaction

### Text Interaction

```text
AURIX > Good evening, Sir.

You > battery

AURIX > Battery is at 78%.

You > cpu

AURIX > Current CPU utilization is 12%.

You > version

AURIX > AURIX version 0.6.0
```

### Voice Interaction

```text
You > /voice

Listening for 5 seconds...

Recognized: Battery status.
Language: en

AURIX > Battery is at 78%.
```

When speech output is enabled, AURIX also delivers the response audibly.

### Online Voice Activation

```text
You > /tts online

Online speech synthesis sends permitted response
text to an external service.

Type YES to enable online synthesis: YES

AURIX > Online voice synthesis enabled.

You > /tts test

AURIX > All voice systems are operational, Sir.
At least the important ones.
```

### Voice Configuration Status

```text
You > /tts status

Text-to-Speech Configuration

Voice enabled: True
Online permitted: True
Fallback enabled: True
Last backend: edge-tts
Last voice: en-IN-NeerjaNeural
```

The outputs above are illustrative. Actual system values, voice availability and performance depend on the execution environment.

## Speech Recognition Architecture

AURIX uses OpenAI Whisper for local multilingual speech recognition.

### Model Configuration

| Parameter | Configuration |
|---|---|
| Model | Whisper Base |
| Parameters | Approximately 74 million |
| Inference framework | PyTorch |
| Execution device | CPU |
| Precision | FP32 |
| CPU threads | 4 |
| Input sample rate | 16,000 Hz |
| Audio channels | Mono |
| Audio representation | Float32 |
| Default recording duration | 5 seconds |
| Language detection | Automatic |
| Model initialization | Lazy loading |
| Processing mode | Local |

### Speech Processing Pipeline

```text
Microphone Input
       |
Audio Recording
       |
Sample Rate Conversion
       |
DC Offset Removal
       |
Silence Detection
       |
Whisper Inference
       |
Language Detection
       |
Text Normalization
       |
Command Execution
```

The speech recognition model is loaded when required and reused for subsequent transcription requests.

### Real-Time Factor

Speech recognition performance is evaluated using the real-time factor:

```text
RTF = Inference Time / Audio Duration
```

For example:

```text
Audio duration: 5 seconds
Inference time: 2 seconds

RTF = 2 / 5 = 0.4
```

| RTF | Interpretation |
|---|---|
| Less than 1 | Inference faster than audio duration |
| Equal to 1 | Inference matches audio duration |
| Greater than 1 | Inference slower than audio duration |

This metric measures transcription inference performance and excludes recording, initial model loading and preprocessing overhead.

## Text-to-Speech Architecture

AURIX implements interchangeable speech synthesis backends through an abstract interface.

```text
                  ResponseController
                          |
                     TTSManager
                          |
                     TTSBackend
                          |
              +-----------+-----------+
              |                       |
          OnlineTTS               OfflineTTS
              |                       |
           Edge TTS                pyttsx3
              |                       |
          AudioPlayer             Windows SAPI5
```

### Online Speech Configuration

| Parameter | Default Value |
|---|---|
| Backend | Edge TTS |
| English voice | en-IN-NeerjaNeural |
| Hindi voice | hi-IN-SwaraNeural |
| Voice preference | Female |
| Speech rate | -5% |
| Pitch | -5 Hz |
| Volume | +0% |
| Synthesis timeout | 20 seconds |
| Audio format | MP3 |
| Maximum text length | 2,000 characters |
| Audio storage | Temporary directory |
| Online mode | Disabled by default |

### Offline Speech Configuration

| Parameter | Default Value |
|---|---|
| Backend | pyttsx3 |
| Speech engine | Windows SAPI5 |
| Voice selection | Automatic |
| Female voice preference | Enabled |
| Speech rate | 175 words per minute |
| Volume | 1.0 |
| Engine initialization | Lazy |
| Internet requirement | None |

Offline voice availability depends on the speech packages installed on the host operating system.

### Hybrid Backend Selection

| Condition | Selected Output |
|---|---|
| Speech disabled | Text only |
| Online mode enabled and response permitted | Online neural speech |
| Online mode disabled | Offline speech |
| Sensitive response | Offline speech |
| Online synthesis fails with fallback enabled | Offline speech |
| Online synthesis fails with fallback disabled | Text only |
| Both speech backends fail | Text only |

### Speech Performance Metrics

The speech subsystem records:

- Selected speech backend.
- Selected voice.
- Requested language.
- Speech synthesis duration.
- Audio playback duration.
- Generated audio size.
- Combined speech processing duration.

```text
Total Duration = Synthesis Time + Playback Time
```

For offline speech, synthesis and playback are measured together because the underlying speech engine does not expose these durations separately through the current implementation.

## Multilingual Support

| Capability | English | Hindi | Hinglish |
|---|---|---|---|
| Speech recognition | Supported | Supported by model | Experimental |
| Online neural speech | Implemented | Implemented | Experimental |
| Offline speech | Voice-dependent | Voice-dependent | Experimental |
| Registered command execution | Implemented | Planned | Planned |
| ML intent classification | Planned | Planned | Planned |

Multilingual speech recognition and synthesis do not currently imply full multilingual command understanding.

## Software Engineering Principles

AURIX incorporates several software engineering principles and design patterns.

| Principle | Application |
|---|---|
| Single Responsibility Principle | Separation of recognition, execution and response delivery |
| Dependency Inversion | Abstract speech backend interfaces |
| Strategy Pattern | Interchangeable speech synthesis backends |
| Dependency Injection | Testable recognition and synthesis components |
| Separation of Concerns | Independent core, audio, speech and TTS modules |
| Lazy Initialization | Deferred speech model and engine loading |
| Graceful Degradation | Online, offline and text-only operation |
| Defensive Programming | Input validation and structured error handling |
| Privacy by Default | Local processing and restricted online synthesis |
| Least Privilege | Permission-based command execution |

## Automated Testing

AURIX uses pytest and unittest.mock to validate individual modules and application behavior.

### Run the Complete Test Suite

```powershell
python -m pytest -q
```

For detailed output:

```powershell
python -m pytest -v
```

### Test Suite Distribution

| Test Module | Test Cases |
|---|---:|
| Assistant engine | 20 |
| Command registry | 17 |
| Configuration | 10 |
| Security manager | 15 |
| Logging | 5 |
| Audio devices | 8 |
| Audio recorder | 8 |
| Audio processor | 12 |
| Silence detection | 8 |
| WAV file management | 8 |
| Audio resampling | 10 |
| Speech data models | 5 |
| Speech recognition | 10 |
| Voice controller | 7 |
| TTS data models | 7 |
| Online speech synthesis | 8 |
| Offline speech synthesis | 7 |
| Hybrid TTS manager | 10 |
| Response controller | 5 |
| **Total** | **180** |

### Testing Methodology

- Unit testing.
- Mock-based dependency testing.
- Configuration validation.
- Input validation testing.
- Command execution testing.
- Permission and authorization testing.
- Audio processing validation.
- Speech model initialization testing.
- Speech recognition error handling.
- Speech synthesis backend testing.
- Automatic fallback testing.
- Privacy-aware routing verification.
- Temporary audio file cleanup testing.
- Response delivery testing.
- Resource cleanup verification.
- Regression testing.

External speech services, microphone devices and audio playback components are mocked where appropriate to improve test reproducibility.

### Test Status

```text
Previously verified tests: 143
New TTS-related tests:       37
Total planned test suite:   180
```

The automated test suite does not replace manual verification of microphone recording, actual speech quality, audio playback or external service availability.

## Security and Privacy

AURIX is designed with privacy-conscious defaults and application-level security controls.

### Security Controls

- Permission-based command authorization.
- Explicit confirmation for sensitive operations.
- Restricted command prevention.
- Allowlist-based automation.
- Input validation.
- Structured exception handling.
- Secure configuration management.
- Controlled access to external speech synthesis.

### Voice Privacy

- Microphone activation is currently initiated explicitly.
- Speech recognition is performed locally using Whisper.
- Raw microphone recordings are not automatically saved.
- Online speech synthesis is disabled by default.
- Online synthesis requires explicit permission.
- General command responses are routed to local speech synthesis.
- Sensitive responses bypass online speech services.
- Temporary generated audio files are removed after playback under normal execution.

When online speech synthesis is enabled, permitted response text is transmitted to an external speech service. Availability and processing behavior depend on that service.

### Private Files

The following files and directories are excluded from version control:

```text
.env
.venv/
venv/
logs/
recordings/
models/
__pycache__/
.pytest_cache/
*.log
*.wav
*.mp3
*.joblib
*.pkl
*.db
*.sqlite3
```

AURIX's security mechanisms operate at the application level and are not intended to replace operating system security or sandboxing.

## Windows Compatibility

AURIX is currently developed and tested primarily on Windows 11.

The speech recognition implementation uses the original OpenAI Whisper package with CPU-based PyTorch to address compatibility issues encountered with CTranslate2 under Windows Application Control.

The offline speech synthesis subsystem uses Windows SAPI5.

### Troubleshooting

Verify available audio devices:

```powershell
python -m sounddevice
```

Verify installed dependencies:

```powershell
python -m pip check
```

Check PyTorch installation:

```powershell
python -c "import torch; print(torch.__version__)"
```

Check speech synthesis dependencies:

```powershell
python -c "import edge_tts; print('Edge TTS available')"
```

```powershell
python -c "import pyttsx3; print('Offline TTS available')"
```

```powershell
python -c "import pygame; print('Audio playback available')"
```

If microphone access fails, verify Windows microphone permissions and the selected input device.

If offline speech synthesis fails, verify that Windows speech packages and compatible SAPI5 voices are installed.

If online synthesis fails, verify network connectivity or switch to offline mode.

## Development Progress

| Day | Version | Development Milestone | Test Cases |
|---|---|---|---:|
| 1 | v0.1.0 | Project foundation and basic assistant | 10 |
| 2 | v0.2.0 | Command registry and modular architecture | 37 |
| 3 | v0.3.0 | Security, configuration and logging | 67 |
| 4 | v0.4.0 | Microphone and digital audio processing | 111 |
| 5 | v0.5.0 | Multilingual speech recognition | 143 |
| 6 | v0.6.0 | Hybrid text-to-speech and voice interaction | 180 |

The v0.6.0 test count represents the expanded test suite, pending final release verification.

## Development Roadmap

### Phase 1 — Foundation and Voice Systems

- [x] Day 1: Project initialization and basic assistant.
- [x] Day 2: Modular command execution architecture.
- [x] Day 3: Security, configuration and logging.
- [x] Day 4: Microphone recording and audio processing.
- [x] Day 5: Multilingual speech recognition.
- [x] Day 6: Hybrid speech synthesis implementation.
- [ ] Day 7: Wake word detection and continuous voice interaction.

### Phase 2 — Machine Learning Intelligence

- [ ] Day 8: Multilingual intent dataset development.
- [ ] Day 9: Classical machine learning intent classification.
- [ ] Day 10: Entity extraction and confidence estimation.
- [ ] Day 11: Hybrid intelligence and contextual processing.

### Phase 3 — Desktop Automation

- [ ] Day 12: Application launching and window management.
- [ ] Day 13: File and directory operations.
- [ ] Day 14: System controls and automation.
- [ ] Day 15: Browser and hardware interaction.

### Phase 4 — Memory and Personality

- [ ] Day 16: Persistent contextual memory.
- [ ] Day 17: Advanced personality and humor.
- [ ] Day 18: Proactive suggestions and contextual assistance.

### Phase 5 — Graphical User Interface

- [ ] Day 19: Desktop graphical interface.
- [ ] Day 20: Animated assistant interface and voice visualization.
- [ ] Day 21: Complete interface integration.

### Phase 6 — Production and Deployment

- [ ] Day 22: Comprehensive testing and security review.
- [ ] Day 23: Performance optimization.
- [ ] Day 24: Documentation, demonstration and final release.

## Current Limitations

- Voice input requires explicit activation using `/voice`.
- Speech recognition uses fixed-duration audio recordings.
- Continuous listening and wake word detection are not yet implemented.
- Command interpretation relies on registered commands and aliases.
- Full multilingual intent classification is not yet available.
- Speech recognition latency depends on CPU performance.
- Speech playback currently uses synchronous execution.
- Offline speech quality depends on installed Windows voices.
- Offline speech synthesis does not currently enforce a hard execution timeout.
- Online neural synthesis depends on external service availability.
- Hinglish recognition and pronunciation remain experimental.
- Desktop automation capabilities are currently limited.
- Persistent contextual memory is under development.
- Graphical user interface is planned.
- Advanced AI reasoning and proactive assistance are planned.

## Long-Term Vision

AURIX aims to evolve into a personalized desktop intelligence assistant capable of:

- Continuous voice interaction.
- Multilingual natural language understanding.
- Classical machine learning-based intent classification.
- Context-aware decision-making.
- Secure desktop automation.
- Persistent user preferences and contextual memory.
- Personalized conversational behavior.
- Proactive recommendations.
- Hybrid online-offline intelligence.
- Interactive graphical visualization.
- Reliable and extensible application integration.

The project serves as a practical exploration of artificial intelligence, machine learning, digital signal processing, software engineering and human-computer interaction.

## Version History

### v0.6.0 — December 8, 2026

- Implemented hybrid text-to-speech architecture.
- Integrated Edge TTS neural speech synthesis.
- Integrated pyttsx3 offline speech synthesis.
- Added configurable female voice selection.
- Added asynchronous online speech generation.
- Implemented automatic offline fallback.
- Added privacy-aware speech routing.
- Implemented runtime voice configuration commands.
- Integrated speech recognition and speech synthesis.
- Added unified response controller.
- Added speech performance metrics.
- Expanded the automated test suite to 180 test cases.

### v0.5.0 — December 7, 2026

- Integrated multilingual Whisper speech recognition.
- Implemented local CPU-based inference.
- Added polyphase audio resampling.
- Implemented reusable speech recognition engine.
- Added voice interaction controller.
- Added transcription performance metrics.
- Verified 143 automated tests.

### v0.4.0 — December 6, 2026

- Implemented microphone recording.
- Added audio device management.
- Implemented digital audio processing.
- Added silence detection and trimming.
- Implemented WAV file management.
- Expanded automated testing to 111 test cases.

### v0.3.0 — December 5, 2026

- Implemented permission-based security architecture.
- Added environment configuration.
- Implemented structured application logging.
- Added command authorization and confirmation mechanisms.
- Expanded automated testing to 67 test cases.

### v0.2.0 — December 4, 2026

- Implemented modular command registry.
- Added command categorization and alias resolution.
- Improved assistant architecture.
- Expanded automated testing to 37 test cases.

### v0.1.0 — December 3, 2026

- Initialized the AURIX project.
- Implemented basic terminal interaction.
- Added personality engine.
- Implemented system monitoring commands.
- Established the initial automated test suite.

## Author

**Kunwar Surya Pratap Singh Rathore**

B.Tech — Smart Manufacturing

PDPM Indian Institute of Information Technology, Design and Manufacturing, Jabalpur

Areas of Interest:

- Artificial Intelligence
- Machine Learning
- Software Engineering
- Robotics
- Open Source Development

GitHub: [suryapsrathore339-hue](https://github.com/suryapsrathore339-hue)

## Contributions and Feedback

AURIX is an actively developed independent project.

Technical suggestions, architectural improvements, bug reports and constructive feedback are welcome through GitHub Issues.

---

**AURIX — Autonomous Unified Response and Intelligence eXecutive**

Developed as an independent AI and software engineering project.