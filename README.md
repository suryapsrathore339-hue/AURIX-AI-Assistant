# AURIX — Autonomous Unified Response and Intelligence eXecutive

![Version](https://img.shields.io/badge/version-0.7.0-blue)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Tests](https://img.shields.io/badge/tests-220%20passed-brightgreen)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)
![Status](https://img.shields.io/badge/status-Active%20Development-orange)

AURIX is a modular, security-conscious desktop intelligence assistant designed to combine conversational voice interaction, machine learning, system monitoring, contextual intelligence and desktop automation.

The project follows a hybrid architecture that combines local processing with optional online services, prioritizing privacy, reliability, extensibility and controlled system access.

## Current Version

**Version:** 0.7.0 — Wake Word and Conversation Engine

**Development Status:** Active Development

**Automated Tests:** 220 passed

**Primary Platform:** Windows 11

## Key Features

### Core Assistant Engine

- Modular command processing architecture.
- Command registration and alias management.
- Structured command routing.
- Configurable assistant identity and personality.
- Centralized exception handling.
- Extensible handler architecture.
- Interactive terminal interface.

### System Monitoring

- CPU utilization.
- RAM utilization.
- Battery percentage and charging status.
- Disk usage and storage information.
- Operating system information.
- System uptime.
- Date and time information.

### Security and Privacy

- Permission-based command execution.
- Explicit action allowlisting.
- Confirmation requirements for sensitive operations.
- Restricted command protection.
- Environment-based configuration.
- Rotating application logs.
- Secure handling of configuration secrets.
- Explicit consent before continuous microphone monitoring.
- Local processing of wake word detection.
- Offline speech synthesis for responses marked as sensitive.

### Audio Processing

- Microphone device discovery.
- Audio device validation.
- Mono audio recording.
- Audio resampling.
- Audio normalization.
- Root Mean Square analysis.
- Peak amplitude detection.
- Clipping detection.
- DC offset removal.
- Silence detection.
- WAV file management.
- Continuous audio streaming.
- Bounded audio queues.
- Audio stream statistics and overflow handling.

### Speech Recognition

AURIX uses OpenAI Whisper for local speech-to-text processing.

- Multilingual speech recognition.
- Automatic language detection.
- English and Hindi speech transcription.
- Hinglish speech support through multilingual recognition.
- Lazy speech model initialization.
- Configurable CPU inference.
- Real-time factor measurement.
- Silence-aware transcription.
- Command text normalization.

### Text-to-Speech Engine

AURIX implements a hybrid speech synthesis architecture.

**Online Speech Synthesis**

- Edge TTS integration.
- Configurable female neural voices.
- English and Hindi voice selection.
- Adjustable speech rate, pitch and volume.
- Explicit consent before enabling online synthesis.

**Offline Speech Synthesis**

- pyttsx3 integration.
- Windows SAPI5 speech engine.
- Female voice preference where supported.
- Offline fallback mechanism.
- Configurable speech rate and volume.

**Response Management**

- Unified text and voice responses.
- Configurable voice activation.
- Sensitive response protection.
- Speech synthesis error handling.
- Graceful fallback to terminal output.

### Wake Word Detection

Introduced in version 0.7.0.

- openWakeWord integration.
- ONNX Runtime inference.
- Local wake word processing.
- Continuous microphone monitoring.
- Configurable detection threshold.
- Detection cooldown management.
- Audio discontinuity handling.
- Wake word detection statistics.
- Configurable standby timeout.
- Safe microphone resource cleanup.

The current development wake phrase is:

`Hey Jarvis`

A custom `Hey AURIX` wake word model is planned for a future release.

### Conversational Voice Engine

- Finite state machine-based conversation management.
- Wake word-triggered conversation activation.
- Multi-turn voice interaction architecture.
- Configurable conversation timeout.
- Configurable maximum conversation turns.
- Follow-up command processing.
- Conversation termination commands.
- Automatic return to standby.
- Microphone monitoring controls.
- Transcription and inference diagnostics.
- Exception recovery and resource cleanup.

The conversation engine is implemented and covered by automated tests. Physical microphone and speaker integration is undergoing manual verification.

## System Architecture

```text
                    User
                      |
           Text or Voice Input
                      |
        +-------------+-------------+
        |                           |
   Terminal Input             Microphone
        |                           |
        |                   Audio Streaming
        |                           |
        |                  Wake Word Detector
        |                           |
        |                 Conversation Controller
        |                           |
        |                   Speech Recognition
        |                           |
        +-------------+-------------+
                      |
               Command Engine
                      |
              Command Registry
                      |
              Security Manager
                      |
              Command Handlers
                      |
             Response Controller
                      |
        +-------------+-------------+
        |                           |
   Terminal Output             TTS Manager
                                    |
                          +---------+---------+
                          |                   |
                     Offline TTS         Online TTS
                          |                   |
                          +---------+---------+
                                    |
                              Audio Output
```

## Conversation State Machine

The conversation controller uses a finite state machine to manage voice interactions.

| State | Description |
|---|---|
| IDLE | Continuous microphone monitoring is inactive. |
| STANDBY | Waiting for the wake word. |
| LISTENING | Capturing and transcribing spoken input. |
| PROCESSING | Interpreting and executing commands. |
| SPEAKING | Delivering the assistant's response. |
| ERROR | Recovering from a conversation subsystem failure. |
| STOPPED | Conversation controller has been closed. |

A typical conversation follows this sequence:

```text
IDLE
  |
STANDBY
  |
Wake Word Detected
  |
SPEAKING
  |
LISTENING
  |
PROCESSING
  |
SPEAKING
  |
  +---- Follow-up Command ----> LISTENING
  |
  +---- Conversation Ends ----> STANDBY
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Terminal Interface | Rich |
| System Monitoring | psutil |
| Configuration Management | python-dotenv |
| Numerical Computing | NumPy |
| Signal Processing | SciPy |
| Audio Recording | sounddevice |
| Speech Recognition | OpenAI Whisper |
| Speech Model Inference | PyTorch |
| Online Text-to-Speech | Edge TTS |
| Offline Text-to-Speech | pyttsx3 |
| Audio Playback | Pygame |
| Wake Word Detection | openWakeWord |
| Wake Word Inference | ONNX Runtime |
| Automated Testing | pytest |
| Version Control | Git and GitHub |

## Project Structure

```text
AURIX-AI-Assistant/
|
|-- aurix/
|   |-- __init__.py
|   |-- config.py
|   |
|   |-- core/
|   |   |-- __init__.py
|   |   |-- assistant.py
|   |   |-- command.py
|   |   |-- router.py
|   |   |-- security.py
|   |   |-- logger.py
|   |   |-- exceptions.py
|   |
|   |-- audio/
|   |   |-- __init__.py
|   |   |-- devices.py
|   |   |-- recorder.py
|   |   |-- processor.py
|   |   |-- silence.py
|   |   |-- wav_io.py
|   |   |-- resampler.py
|   |   |-- stream.py
|   |
|   |-- speech/
|   |   |-- __init__.py
|   |   |-- models.py
|   |   |-- recognizer.py
|   |   |-- controller.py
|   |
|   |-- tts/
|   |   |-- __init__.py
|   |   |-- base.py
|   |   |-- models.py
|   |   |-- player.py
|   |   |-- online.py
|   |   |-- offline.py
|   |   |-- manager.py
|   |   |-- controller.py
|   |
|   |-- wakeword/
|   |   |-- __init__.py
|   |   |-- models.py
|   |   |-- detector.py
|   |
|   |-- conversation/
|   |   |-- __init__.py
|   |   |-- states.py
|   |   |-- controller.py
|   |
|   |-- automation/
|   |   |-- __init__.py
|   |   |-- system.py
|   |
|   |-- handlers/
|   |   |-- __init__.py
|   |   |-- personality.py
|   |   |-- system.py
|   |   |-- utility.py
|   |
|   |-- personality/
|       |-- __init__.py
|       |-- responses.py
|
|-- tests/
|-- main.py
|-- requirements.txt
|-- README.md
|-- .env.example
|-- .gitignore
```

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/suryapsrathore339-hue/AURIX-AI-Assistant.git
cd AURIX-AI-Assistant
```

### 2. Create a Virtual Environment

```powershell
py -3.12 -m venv .venv
```

### 3. Activate the Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Upgrade pip

```bash
python -m pip install --upgrade pip
```

### 5. Install PyTorch

For CPU-based speech recognition:

```bash
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
```

### 6. Install Project Dependencies

```bash
python -m pip install -r requirements.txt
```

### 7. Download Wake Word Models

```bash
python -c "from openwakeword.utils import download_models; download_models()"
```

This downloads the pretrained wake word models and supporting audio feature extraction models.

### 8. Configure Environment Variables

```powershell
Copy-Item .env.example .env
```

Modify the environment configuration according to your requirements.

### 9. Verify Dependencies

```bash
python -m pip check
```

### 10. Run AURIX

```bash
python main.py
```

## Available Commands

### General Commands

| Command | Description |
|---|---|
| hello | Greet AURIX |
| who are you | Display assistant identity |
| help | Display available commands |
| version | Display current version |
| exit | Exit the application |

### System Commands

| Command | Description |
|---|---|
| cpu | Display CPU utilization |
| ram | Display RAM utilization |
| battery status | Display battery information |
| disk | Display storage information |
| system status | Display system information |
| uptime | Display system uptime |
| time | Display current time |
| date | Display current date |

### Voice Commands

| Command | Description |
|---|---|
| /voice | Record and process a spoken command |
| /tts on | Enable voice output |
| /tts off | Disable voice output |
| /tts online | Enable optional online speech synthesis |
| /tts offline | Switch to offline speech synthesis |
| /tts status | Display speech synthesis configuration |
| /tts test | Test speech output |

### Wake Word Commands

| Command | Description |
|---|---|
| /wake on | Enable continuous wake word monitoring |
| /wake off | Disable wake word monitoring from terminal mode |
| /wake status | Display wake word configuration |

While continuous monitoring is running, press `Ctrl+C` to return to terminal mode or use the supported spoken termination command during an active conversation.

### Spoken Conversation Commands

| Command | Description |
|---|---|
| Hey Jarvis | Activate conversation mode |
| Battery status | Request battery information |
| CPU usage | Request CPU information |
| Go to sleep | Return to wake word standby |
| Stop listening | Disable continuous microphone monitoring |

## Example Conversation

The following illustrates the intended conversational workflow:

```text
You > /wake on

Continuous microphone monitoring will be enabled.
Type YES to activate: YES

Starting wake word monitoring...
Waiting for wake word: Hey Jarvis

User: Hey Jarvis

Wake word detected!

AURIX > At your service, Sir.
What can I do for you?

Listening for spoken command...

User: Battery status

AURIX > Your battery is currently at 80%.

User: CPU usage

AURIX > Current CPU utilization is 12%.

User: Go to sleep

AURIX > Returning to standby, Sir.

Waiting for wake word: Hey Jarvis
```

## Wake Word Configuration

| Parameter | Default Value |
|---|---|
| Development Wake Phrase | Hey Jarvis |
| Wake Word Model | hey_jarvis |
| Inference Backend | ONNX |
| Sample Rate | 16,000 Hz |
| Audio Channels | 1 |
| Audio Chunk Duration | 80 ms |
| Samples per Chunk | 1,280 |
| Audio Format | 16-bit PCM |
| Detection Threshold | 0.60 |
| Detection Cooldown | 2 seconds |
| Queue Capacity | 32 chunks |
| Conversation Timeout | 30 seconds |
| Maximum Conversation Turns | 5 |
| Standby Timeout | 300 seconds |

These parameters are configurable within the application configuration, subject to validation and model compatibility.

## Testing

AURIX follows an incremental development and automated testing approach.

Run the complete test suite:

```bash
python -m pytest -q
```

Latest verified result:

```text
220 passed in 2.35s
```

### Test Coverage Areas

- Core assistant functionality.
- Command registration and routing.
- Configuration validation.
- Permission and security enforcement.
- Logging.
- Audio device management.
- Audio recording and signal processing.
- Silence detection.
- Audio resampling.
- Speech recognition.
- Voice command processing.
- Text-to-speech models.
- Online and offline speech synthesis.
- Response management.
- Continuous audio streaming.
- Wake word detection.
- Conversation state transitions.
- Conversation controller behavior.
- Exception recovery and resource cleanup.

### Testing Progress

| Development Version | Cumulative Automated Tests |
|---|---:|
| v0.1.0 | 10 |
| v0.2.0 | 37 |
| v0.3.0 | 67 |
| v0.4.0 | 111 |
| v0.5.0 | 143 |
| v0.6.0 | 180 |
| v0.7.0 | 220 |

Automated tests use mock objects where appropriate to isolate hardware-dependent components. Passing automated tests does not guarantee physical microphone compatibility, wake word accuracy or audible speech playback on every system.

## Development Roadmap

| Version | Development Milestone | Status |
|---|---|---|
| v0.1.0 | Initial assistant architecture | Completed |
| v0.2.0 | Modular command engine | Completed |
| v0.3.0 | Security, configuration and logging | Completed |
| v0.4.0 | Audio processing pipeline | Completed |
| v0.5.0 | Multilingual speech recognition | Completed |
| v0.6.0 | Hybrid text-to-speech engine | Implemented |
| v0.7.0 | Wake word and conversation engine | Automated tests passed |
| Upcoming | Multilingual intent dataset | Planned |
| Upcoming | Classical ML intent classification | Planned |
| Upcoming | Entity extraction and confidence scoring | Planned |
| Upcoming | Hybrid intelligence and contextual processing | Planned |
| Upcoming | Application and window automation | Planned |
| Upcoming | File and directory management | Planned |
| Upcoming | Browser and system automation | Planned |
| Upcoming | Persistent contextual memory | Planned |
| Upcoming | Advanced personality engine | Planned |
| Upcoming | Proactive intelligent suggestions | Planned |
| Upcoming | Graphical desktop interface | Planned |
| Upcoming | Animated assistant interface | Planned |
| v1.0.0 | Integrated desktop intelligence assistant | Planned |

## Planned Machine Learning Architecture

AURIX will introduce a custom classical machine learning pipeline for natural-language intent recognition.

The planned pipeline includes:

- Multilingual intent dataset construction.
- English, Hindi and Hinglish command examples.
- Text preprocessing and normalization.
- TF-IDF feature extraction.
- Logistic Regression and Support Vector Machine evaluation.
- Intent confidence estimation.
- Unknown-intent rejection.
- Entity extraction.
- Context-aware command routing.
- Model evaluation and error analysis.

The machine learning subsystem will complement the existing rule-based command engine rather than bypass its security controls.

## Privacy and Security Principles

AURIX is designed around the following principles:

- Local-first processing where practical.
- Explicit permission before activating continuous microphone monitoring.
- No intentional permanent storage of raw microphone recordings during normal wake word monitoring.
- Offline processing of wake word detection and speech recognition.
- Explicit opt-in for online speech synthesis.
- Restricted execution of system operations.
- Confirmation before sensitive actions.
- Separation of natural-language interpretation and command execution.
- Protection of API credentials and environment variables.
- Graceful failure and recovery.

The application-level permission system is not a replacement for operating system security controls.

## Current Limitations

- The development wake phrase is Hey Jarvis rather than a custom Hey AURIX model.
- Natural-language command understanding currently relies primarily on rule-based command matching.
- Continuous voice interaction uses fixed-duration recording windows.
- Physical microphone and speaker integration requires further manual verification.
- Speech recognition performance depends on available hardware.
- Offline female voice availability depends on installed operating system voices.
- Online speech synthesis requires internet connectivity.
- Wake word detection does not provide speaker authentication.
- Desktop automation and persistent contextual memory are under development.
- A graphical user interface is not yet available.

## Project Objectives

AURIX is being developed as an engineering and applied artificial intelligence project focused on:

- Modular software architecture.
- Applied machine learning.
- Natural-language processing.
- Audio signal processing.
- Speech recognition and synthesis.
- Real-time inference.
- Desktop automation.
- Secure command execution.
- Human-computer interaction.
- Automated software testing.
- Production-oriented development practices.

The long-term objective is to develop a reliable, extensible and personalized desktop intelligence assistant capable of understanding natural-language requests and performing authorized system operations.

## Author

**Kunwar Surya Pratap Singh Rathore**

B.Tech in Smart Manufacturing (2025–2029)

PDPM Indian Institute of Information Technology, Design and Manufacturing, Jabalpur

Aspiring AI/ML Engineer

Technical Interests:

- Artificial Intelligence and Machine Learning
- Deep Learning
- Natural Language Processing
- Computer Vision
- Robotics and Intelligent Systems
- Software Engineering
- Open Source Development
- Competitive Programming

GitHub: [suryapsrathore339-hue](https://github.com/suryapsrathore339-hue)

## Acknowledgements

This project utilizes open-source technologies and pretrained models developed by the Python, OpenAI Whisper, openWakeWord, ONNX Runtime, PyTorch and broader open-source communities.

## Project Status

AURIX is currently under active development. New capabilities, architectural improvements, automated tests and documentation are introduced incrementally.

Copyright 2026 Kunwar Surya Pratap Singh Rathore.