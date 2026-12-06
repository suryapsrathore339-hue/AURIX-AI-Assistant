# AURIX — Autonomous Unified Response and Intelligence eXecutive

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![Version](https://img.shields.io/badge/Version-0.4.0-blue)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows)
![NumPy](https://img.shields.io/badge/NumPy-Audio%20Processing-013243?logo=numpy)
![Testing](https://img.shields.io/badge/Testing-Pytest-green)
![Security](https://img.shields.io/badge/Security-Enabled-green)
![Status](https://img.shields.io/badge/Status-Active%20Development-orange)

## Overview

**AURIX (Autonomous Unified Response and Intelligence eXecutive)** is a modular, intelligent desktop assistant designed to combine artificial intelligence, machine learning, voice interaction, system automation and contextual intelligence into a unified personal assistant.

Inspired by futuristic intelligent assistants, AURIX aims to provide a natural, personalised and secure human-computer interaction experience through a planned hybrid offline-online architecture.

The project is being developed incrementally with an emphasis on modular software architecture, security, automated testing, maintainability and practical AI integration.

## Project Vision

AURIX aims to become an intelligent desktop companion capable of:

- Understanding English, Hindi and Hinglish commands.
- Communicating through a natural female voice.
- Responding with a witty, respectful and personalised personality.
- Performing secure desktop automation.
- Understanding user intent using classical machine learning.
- Maintaining contextual conversation memory.
- Providing proactive recommendations.
- Operating through a hybrid offline-online intelligence architecture.
- Interacting through a modern graphical interface.

## Current Features

### 1. Core Assistant Engine

- Interactive terminal-based interface.
- Modular command execution architecture.
- Dynamic command registration.
- Command alias management.
- Case-insensitive command recognition.
- Input validation and normalisation.
- Centralised exception handling.
- Graceful application shutdown.
- Dynamic help and command discovery.

### 2. Personality Engine

- Time-based personalised greetings.
- Respectful communication.
- Witty and humorous responses.
- Randomised fallback responses.
- Personalised farewell messages.
- Configurable assistant identity and user title.

### 3. System Monitoring

- Real-time CPU utilisation.
- Logical CPU core detection.
- RAM utilisation and memory statistics.
- Battery percentage and charging status.
- Disk utilisation and storage information.
- Operating system information.
- Processor information.
- System uptime.

### 4. Configuration Management

- Environment-based configuration.
- `.env` integration.
- Immutable configuration dataclasses.
- Configuration validation.
- Environment-specific settings.
- Protected API key representation.
- Configurable language, personality and voice preferences.
- Configurable audio sampling rate and recording duration.

### 5. Logging Infrastructure

- Centralised application logging.
- Configurable logging levels.
- Rotating log files.
- Timestamped application events.
- Command execution tracking.
- Security event logging.
- Audio recording event logging.
- Exception monitoring.

### 6. Security Infrastructure

- Permission-based command execution.
- Explicit action allowlisting.
- Sensitive operation confirmation.
- Restricted command blocking.
- Alias-independent security enforcement.
- Fail-closed confirmation handling.
- Private configuration protection.
- Prevention of unapproved sensitive operations.

### 7. Microphone and Audio Infrastructure

Introduced in **v0.4.0**.

- Automatic audio device discovery.
- Input and output device classification.
- Default microphone identification.
- Sampling rate compatibility validation.
- Configurable microphone selection.
- Blocking mono audio recording.
- Float32 NumPy audio representation.
- Audio recording metadata management.
- Read-only captured audio buffers.
- Recording duration validation.
- Audio-specific exception handling.

### 8. Digital Audio Processing

- Peak amplitude calculation.
- Root Mean Square (RMS) analysis.
- Mean amplitude calculation.
- Digital signal level measurement (dBFS).
- DC offset removal.
- Peak amplitude normalisation.
- Near-clipping detection.
- Audio sample validation.
- NaN and infinity detection.
- Structured audio statistics.

### 9. Silence Detection

- RMS-based audio activity detection.
- Configurable silence thresholds.
- Frame-based audio analysis.
- Active and silent frame classification.
- Silence ratio calculation.
- Leading and trailing silence trimming.
- Preservation of internal speech pauses.
- Completely silent recording detection.

### 10. WAV File Management

- Float32-to-Int16 PCM conversion.
- Int16-to-Float32 conversion.
- 16-bit PCM WAV encoding.
- WAV file decoding.
- Audio metadata preservation.
- WAV format validation.
- Existing recording overwrite prevention.
- Explicit approval before saving recordings in the audio experiment.
- Local recording privacy protection through Git exclusions.

## System Architecture

```mermaid
flowchart TD
    A[User Input] --> B[Terminal Interface]
    B --> C[Input Validation]
    C --> D[Command Registry]
    D --> E[Security Manager]
    E --> F{Permission Decision}
    F -->|Allowed| G[Command Handler]
    F -->|Confirmation Required| H[User Confirmation]
    F -->|Denied| I[Security Response]
    H -->|Approved| G
    H -->|Rejected| I
    G --> J[Personality and Response Engine]
    J --> K[User Response]
    I --> K
    D --> L[Logging Infrastructure]
    E --> L
    G --> L
```

## Audio Processing Architecture

```mermaid
flowchart TD
    A[Physical Microphone] --> B[Audio Device Manager]
    B --> C[Audio Recorder]
    C --> D[Float32 NumPy Samples]
    D --> E[Audio Validation]
    E --> F[DC Offset Removal]
    F --> G[Audio Statistics]
    G --> H[Silence Detection]
    H --> I{Audio Activity Detected}
    I -->|No| J[Silent Recording Response]
    I -->|Yes| K[Silence Trimming]
    K --> L[Peak Normalisation]
    L --> M[Processed Audio]
    M --> N{Save Recording}
    N -->|Approved| O[16-bit PCM Conversion]
    O --> P[Local WAV File]
    N -->|Rejected| Q[No File Saved]
    M -. Future Integration .-> R[Speech Recognition]
```

The audio infrastructure currently operates independently of the terminal command interface. Speech recognition and voice-command integration are planned for subsequent versions.

## Technology Stack

| Technology | Purpose | Status |
|---|---|---|
| Python 3.12 | Core programming language | Implemented |
| NumPy | Numerical audio processing | Implemented |
| SoundDevice | Microphone interaction | Implemented |
| PortAudio | Audio hardware interface | Implemented |
| Wave | PCM WAV file management | Implemented |
| Psutil | System monitoring | Implemented |
| Rich | Terminal interface | Implemented |
| Python-dotenv | Environment configuration | Implemented |
| Dataclasses | Structured data models | Implemented |
| Logging | Application monitoring | Implemented |
| Pytest | Automated testing | Implemented |
| Unittest Mock | Hardware-independent testing | Implemented |
| Faster-Whisper | Speech recognition | Planned |
| Edge TTS | Female voice synthesis | Planned |
| OpenWakeWord | Wake-word detection | Planned |
| Scikit-learn | Intent classification | Planned |
| SQLite | Contextual memory | Planned |
| PyAutoGUI | Desktop automation | Planned |
| PySide6 | Graphical user interface | Planned |

## Project Structure

```text
AURIX/
│
├── main.py
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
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
│   ├── audio/
│   │   ├── __init__.py
│   │   ├── devices.py
│   │   ├── recorder.py
│   │   ├── processor.py
│   │   ├── silence.py
│   │   └── wav_io.py
│   │
│   ├── automation/
│   │   ├── __init__.py
│   │   └── system.py
│   │
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── personality.py
│   │   ├── system.py
│   │   └── utility.py
│   │
│   └── personality/
│       ├── __init__.py
│       └── responses.py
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
│   └── test_wav_io.py
│
├── logs/                  # Local, Git ignored
├── recordings/            # Local, Git ignored
├── .env                   # Private configuration
└── .venv/                 # Virtual environment
```

## Installation

### Prerequisites

- Python 3.12
- Git
- Windows 10 or Windows 11
- Functional microphone for physical audio recording
- Internet connection for initial dependency installation

### Step 1: Clone the repository

```bash
git clone https://github.com/suryapsrathore339-hue/AURIX-AI-Assistant.git
cd AURIX-AI-Assistant
```

### Step 2: Create a virtual environment

```powershell
py -3.12 -m venv .venv
```

### Step 3: Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 5: Configure environment variables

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

Voice, wake-word and language preferences are configuration foundations for upcoming features.

### Step 6: Run AURIX

```powershell
python main.py
```

## Example Interaction

```text
============================================
                 A U R I X

Autonomous Unified Response and
Intelligence eXecutive

Version: 0.4.0
Architecture: Hybrid
Security: Enabled
Status: Operational
============================================

AURIX: Good evening, Sir.
AURIX is online and ready.

You: hello

AURIX: Good evening, Sir.
AURIX is online and ready.

You: cpu

AURIX: Current CPU utilisation is 12.5%.

You: battery

AURIX: 85% | Charging

You: version

AURIX: AURIX version 0.4.0

You: exit

AURIX: Going offline, Sir.
Try not to break anything without me.
```

*Illustrative interaction. Actual system statistics and responses may vary.*

## Available Commands

| Command | Description |
|---|---|
| `hello` | Personalised greeting |
| `who are you` | Assistant introduction |
| `cpu` | CPU utilisation |
| `ram` | RAM utilisation |
| `battery` | Battery information |
| `disk` | Disk utilisation |
| `system status` | Complete system information |
| `time` | Current system time |
| `date` | Current date |
| `uptime` | System uptime |
| `help` | Available commands |
| `version` | Current AURIX version |
| `exit` | Graceful application shutdown |

## Audio Module Usage

### Discover available microphones

```python
from aurix.audio.devices import AudioDeviceManager

manager = AudioDeviceManager()

for device in manager.list_input_devices():
    print(device.index, device.name)
```

### Check microphone compatibility

```python
from aurix.audio.devices import AudioDeviceManager

manager = AudioDeviceManager()

microphone = manager.get_default_input_device()

print(microphone.name)

print(
    manager.supports_sample_rate(
        microphone.index,
        16000
    )
)
```

### Record audio

```python
from aurix.audio.recorder import AudioRecorder

recorder = AudioRecorder(sample_rate=16000)

recording = recorder.record(duration=5)

print("Sample rate:", recording.sample_rate)
print("Duration:", recording.duration)
print("Frames:", recording.frame_count)
print("Shape:", recording.samples.shape)
```

If the microphone does not support 16 kHz, select a compatible sampling rate. Automatic resampling is planned for a subsequent version.

### Analyse audio

```python
from aurix.audio.processor import AudioProcessor

processor = AudioProcessor()

stats = processor.analyse(recording.samples)

print("Peak:", stats.peak)
print("RMS:", stats.rms)
print("dBFS:", stats.dbfs)
print("Clipping ratio:", stats.clipping_ratio)
```

### Detect silence

```python
from aurix.audio.silence import SilenceDetector

detector = SilenceDetector(
    threshold=0.01,
    frame_duration_ms=30
)

result = detector.analyse(
    recording.samples,
    recording.sample_rate
)

print("Silent frames:", result.silent_frames)
print("Active frames:", result.active_frames)
print("Silence ratio:", result.silence_ratio)
```

### Save and load a WAV recording

```python
from aurix.audio.wav_io import WavFileManager

if input("Save recording? (YES/NO): ").strip() == "YES":
    path = WavFileManager.save(
        recording,
        "recordings/sample.wav"
    )

    loaded = WavFileManager.load(path)

    print(loaded.duration)
```

The save method rejects existing file paths to prevent accidental overwriting.

## Default Audio Configuration

| Parameter | Default value |
|---|---|
| Sampling rate | 16,000 Hz |
| Audio channels | 1 (Mono) |
| Recording duration | 5 seconds |
| Maximum recording duration | 60 seconds |
| Internal data type | Float32 |
| WAV encoding | Signed Int16 PCM |
| Silence threshold | 0.01 RMS |
| Analysis frame duration | 30 milliseconds |
| Normalisation target | 0.95 |
| Near-clipping threshold | 0.999 |

The silence threshold is configurable and may require calibration depending on microphone sensitivity and environmental noise.

## Digital Signal Processing

AURIX implements fundamental digital signal processing operations using NumPy.

| Operation | Mathematical representation |
|---|---|
| Frame count | Sample rate × Duration |
| Peak amplitude | max(abs(x)) |
| RMS amplitude | sqrt(mean(x²)) |
| Mean amplitude | mean(x) |
| Digital signal level | 20 × log10(RMS) |
| DC offset removal | x − mean(x) |
| Normalisation | x / peak × target |
| Silence detection | RMS < threshold |
| Clipping ratio | Near-full-scale samples / Total samples |

These operations establish the foundation for future speech recognition, voice activity detection and real-time audio processing.

## Security Model

AURIX uses a permission-based security architecture.

| Permission | Behaviour |
|---|---|
| READ_ONLY | Informational commands allowed |
| STANDARD | Requires explicit action allowlisting |
| SENSITIVE | Requires allowlisting and user confirmation |
| RESTRICTED | Execution denied |

### Security Principles

- Least privilege.
- Explicit permission management.
- Action allowlisting.
- Sensitive operation confirmation.
- Fail-closed execution.
- Protection of environment variables.
- No unrestricted generated terminal commands.
- Prevention of accidental recording overwrites.
- Local-first handling of captured audio.

The current security manager controls application-level command execution. It is not an operating system sandbox.

## Privacy

AURIX is designed with privacy-conscious development practices.

- Audio recordings remain local in the current version.
- Microphone recording is initiated explicitly.
- The audio experiment requests approval before saving recordings.
- Private recordings are excluded from version control.
- API keys are stored through environment configuration.
- Application logs do not intentionally contain raw audio samples.
- Existing recordings are protected against silent overwriting.

The following files and directories should remain excluded from Git:

```gitignore
.env
.env.*
!.env.example

.venv/
venv/

__pycache__/
*.pyc
.pytest_cache/

logs/
*.log

recordings/
*.wav
*.mp3

models/
*.joblib
*.pkl

*.db
*.sqlite3
```

## Automated Testing

AURIX uses Pytest to maintain software reliability and reduce regressions.

### Test Suite Distribution

| Test module | Designed tests |
|---|---:|
| Assistant engine | 20 |
| Command registry | 17 |
| Configuration | 10 |
| Security infrastructure | 15 |
| Logging infrastructure | 5 |
| Audio device management | 8 |
| Audio recording engine | 8 |
| Digital audio processing | 12 |
| Silence detection | 8 |
| WAV file management | 8 |
| **Total** | **111** |

### Run the complete test suite

```powershell
python -m pytest -v
```

### Run concise test results

```powershell
python -m pytest -q
```

### Run audio-specific tests

```powershell
python -m pytest tests/test_audio_devices.py tests/test_audio_recorder.py tests/test_audio_processor.py tests/test_silence.py tests/test_wav_io.py -v
```

### Testing Strategies

- Unit testing.
- Regression testing.
- Exception handling validation.
- Security permission testing.
- Hardware-independent mocking.
- Floating-point numerical validation.
- Temporary file isolation.
- WAV encoding and decoding round-trip testing.
- File overwrite prevention testing.

Mocked audio tests verify software behaviour independently of microphone hardware. Physical microphone compatibility requires separate integration testing.

## Development Roadmap

### Phase 1 — Foundation

- [x] Project architecture and environment setup
- [x] Core assistant engine
- [x] Personality and response system
- [x] System monitoring
- [x] Modular command registry
- [x] Exception handling
- [x] Configuration management
- [x] Logging infrastructure
- [x] Permission-based security

### Phase 2 — Voice Intelligence

- [x] Audio device discovery
- [x] Microphone recording infrastructure
- [x] Digital audio processing
- [x] Silence detection
- [x] WAV file management
- [ ] Audio resampling
- [ ] Offline speech recognition
- [ ] Multilingual transcription
- [ ] Female voice synthesis
- [ ] Wake-word detection
- [ ] Continuous audio streaming
- [ ] Conversational voice interaction

### Phase 3 — Machine Learning Intelligence

- [ ] Multilingual intent dataset
- [ ] Text preprocessing
- [ ] TF-IDF feature extraction
- [ ] Classical ML intent classification
- [ ] Model evaluation
- [ ] Confidence-based routing
- [ ] Entity extraction
- [ ] Hybrid offline-online intelligence
- [ ] Context-aware responses

### Phase 4 — Desktop Automation

- [ ] Application launching
- [ ] Window management
- [ ] File management
- [ ] Browser automation
- [ ] System control
- [ ] Secure automation handlers
- [ ] User confirmation workflows

### Phase 5 — Contextual Intelligence

- [ ] SQLite-based memory
- [ ] Conversation history
- [ ] User preference management
- [ ] Contextual memory retrieval
- [ ] Advanced personality engine
- [ ] Proactive recommendations

### Phase 6 — User Experience

- [ ] Modern graphical interface
- [ ] Animated intelligence core
- [ ] Voice activity visualisation
- [ ] Real-time system dashboard
- [ ] Integrated assistant experience

### Phase 7 — Finalisation

- [ ] End-to-end integration
- [ ] Security auditing
- [ ] Performance optimisation
- [ ] Comprehensive testing
- [ ] Technical documentation
- [ ] Demonstration video
- [ ] Stable v1.0.0 release

## Version History

### v0.4.0 — Audio Intelligence Infrastructure

**6 December 2026**

- Introduced modular audio architecture.
- Implemented audio device discovery.
- Added microphone compatibility validation.
- Developed configurable audio recording.
- Implemented NumPy-based digital signal processing.
- Added RMS and dBFS calculations.
- Implemented DC offset removal and normalisation.
- Added near-clipping detection.
- Developed frame-based silence detection.
- Implemented silence trimming.
- Added 16-bit PCM WAV encoding and decoding.
- Introduced recording privacy protections.
- Designed 44 audio-specific automated tests.
- Established the foundation for multilingual speech recognition.

### v0.3.0 — Security and Configuration

**5 December 2026**

- Introduced environment-based configuration.
- Implemented configuration validation.
- Developed centralised logging.
- Added rotating log files.
- Introduced permission-based command execution.
- Implemented action allowlisting.
- Added sensitive operation confirmation.
- Expanded the automated test suite.

### v0.2.0 — Modular Command Architecture

**4 December 2026**

- Introduced command registration.
- Implemented command aliases.
- Developed modular command handlers.
- Improved exception handling.
- Added dynamic command discovery.
- Enhanced input validation.
- Expanded automated testing.

### v0.1.0 — Initial Foundation

**3 December 2026**

- Initial project setup.
- Basic assistant implementation.
- Interactive terminal interface.
- Personality engine.
- System monitoring.
- Date and time utilities.
- Initial automated test suite.

## Current Limitations

- Speech-to-text is not yet integrated.
- Text-to-speech is not yet implemented.
- Wake-word detection is planned.
- Audio recording currently uses blocking capture.
- Automatic audio resampling is not yet available.
- Silence detection uses an energy-based heuristic rather than a trained speech detection model.
- Physical microphone performance depends on hardware and driver compatibility.
- The hybrid intelligence architecture remains under development.
- Desktop automation and persistent contextual memory are planned features.

## Engineering Principles

AURIX follows these core engineering principles:

- Modular architecture.
- Separation of concerns.
- Clean and maintainable code.
- Security-first development.
- Privacy-conscious design.
- Test-driven reliability.
- Hardware-independent testing.
- Incremental feature development.
- Extensible AI/ML integration.
- Responsible automation.

## Project Timeline

| Milestone | Date |
|---|---|
| Development started | 3 December 2026 |
| Core architecture | 4 December 2026 |
| Security infrastructure | 5 December 2026 |
| Audio infrastructure | 6 December 2026 |
| Target stable release | 26 December 2026 |

## Author

**Kunwar Surya Pratap Singh Rathore**

B.Tech — Smart Manufacturing  
Indian Institute of Information Technology, Design and Manufacturing, Jabalpur

Areas of interest:

- Artificial Intelligence
- Machine Learning
- Deep Learning
- Intelligent Automation
- Software Engineering
- Open Source Development
- Robotics

GitHub: [suryapsrathore339-hue](https://github.com/suryapsrathore339-hue)

## Project Status

**Active Development — v0.4.0**

AURIX is an independently developed personal AI assistant project focused on practical artificial intelligence, machine learning, secure automation and intelligent human-computer interaction.

The project is continuously evolving toward a multilingual, voice-enabled and context-aware desktop intelligence system.

---

**AURIX — Intelligence with Personality.**

*Beyond commands. Towards intelligence.*