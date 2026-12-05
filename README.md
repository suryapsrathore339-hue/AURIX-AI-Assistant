# AURIX — AI Desktop Assistant

### Autonomous Unified Response and Intelligence eXecutive

![Version](https://img.shields.io/badge/Version-0.3.0-blue)
![Python](https://img.shields.io/badge/Python-3.12-yellow)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D6)
![Architecture](https://img.shields.io/badge/Architecture-Hybrid-purple)
![Security](https://img.shields.io/badge/Security-Enabled-green)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)

## Overview

AURIX is a modular, intelligent personal desktop assistant inspired by JARVIS, designed to combine artificial intelligence, machine learning, voice interaction, desktop automation and contextual intelligence into a unified system.

The project aims to develop a secure, multilingual and personality-driven assistant capable of understanding natural language, interacting with the operating system and assisting users with everyday tasks.

AURIX follows a hybrid architecture that aims to combine offline processing with online intelligence while prioritising security, privacy, modularity and extensibility.

## Current Features

### Core Intelligence Engine

- Modular command registration and execution.
- Dynamic command discovery.
- Command aliases and input normalisation.
- Intent metadata management.
- Category-based command organisation.
- Dynamic help generation.
- Exception handling and fault tolerance.
- Dependency injection.
- Input validation.

### System Monitoring

- Real-time CPU utilisation.
- RAM utilisation and memory information.
- Battery percentage and charging status.
- Disk storage monitoring.
- Operating system information.
- Processor information.
- Logical CPU core detection.
- System uptime tracking.

### Personality Engine

- Time-aware greetings.
- Personalised user addressing.
- Witty and humorous responses.
- Dynamic fallback responses.
- Personalised shutdown messages.
- Configurable personality preferences.

### Utility Functions

- Current date and time.
- System uptime.
- Assistant version information.
- Interactive terminal interface.
- Dynamic command documentation.

### Configuration Management

- Environment-based configuration using python-dotenv.
- Immutable configuration through frozen dataclasses.
- Configuration validation.
- Development, testing and production environments.
- Configurable assistant identity.
- Configurable language and voice preferences.
- Configurable logging levels.
- Environment-based API key management.
- Protection against accidental secret exposure in configuration representations.

### Logging Infrastructure

- Persistent application logging.
- Timestamped execution records.
- Command execution tracking.
- Error and exception monitoring.
- Security event logging.
- Automatic log rotation.
- Configurable logging severity.
- Duplicate handler prevention.
- Maximum log file size of 1 MB.
- Three rotated backup files.

### Security Engine

- Four-level command permission architecture.
- Explicit action allowlists.
- Default-deny policy for state-changing operations.
- Sensitive operation confirmation.
- Restricted command enforcement.
- Fail-closed confirmation handling.
- Centralised security evaluation.
- Alias-based permission bypass prevention.
- Strict Boolean confirmation validation.
- Dependency-injected security manager.

## Security Architecture

| Permission | Description | Example |
|---|---|---|
| READ_ONLY | Information retrieval | CPU, RAM, time |
| STANDARD | Approved low-risk actions | Open Calculator |
| SENSITIVE | Requires explicit confirmation | System shutdown |
| RESTRICTED | Always denied | Arbitrary shell execution |

State-changing commands must be explicitly allowlisted before execution.

Sensitive operations require fresh user confirmation for every execution. Restricted operations cannot be authorised through confirmation.

The current production-facing action allowlist is intentionally empty. Desktop automation examples are simulated until real handlers are implemented and reviewed.

The security engine provides application-level permission enforcement and is not an operating-system sandbox.

## Command Execution Pipeline

```mermaid
flowchart TD
    A[User Input] --> B[Input Validation]
    B --> C[Command Registry]
    C --> D[Command Resolution]
    D --> E[Security Manager]
    E --> F{Permission Level}
    F -->|Restricted| G[Access Denied]
    F -->|Read Only| H[Execute Handler]
    F -->|Standard or Sensitive| I{Action Allowlisted?}
    I -->|No| G
    I -->|Yes| J{Sensitive?}
    J -->|No| H
    J -->|Yes| K{User Confirmation}
    K -->|Approved| H
    K -->|Denied| G
    H --> L[Response Validation]
    L --> M[Personality and Response]
    M --> N[User Output]
    H --> O[Logging Infrastructure]
    G --> O
```

## Project Architecture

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
│   ├── automation/
│   │   ├── __init__.py
│   │   └── system.py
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
│   └── test_logger.py
│
├── logs/                  # Generated locally
├── .env                   # Private configuration
├── .env.example
├── .gitignore
├── requirements.txt
├── main.py
└── README.md
```

## Technology Stack

| Technology | Purpose | Status |
|---|---|---|
| Python 3.12 | Core development | Implemented |
| psutil | System monitoring | Implemented |
| Rich | Interactive terminal interface | Implemented |
| python-dotenv | Environment management | Implemented |
| Python Logging | Application logging | Implemented |
| pytest | Automated testing | Implemented |
| unittest.mock | Security and execution testing | Implemented |
| NumPy | Audio and numerical processing | Planned |
| scikit-learn | Classical ML intent classification | Planned |
| Faster Whisper | Multilingual speech recognition | Planned |
| Edge TTS | Voice synthesis | Planned |
| OpenWakeWord | Wake-word detection | Planned |
| SQLite | Persistent contextual memory | Planned |
| PyAutoGUI | Desktop automation | Planned |
| PySide6 | Graphical user interface | Planned |
| FastAPI | API integration | Planned |

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/suryapsrathore339-hue/AURIX-AI-Assistant.git
```

### 2. Navigate to the project

```bash
cd AURIX-AI-Assistant
```

### 3. Create a virtual environment

```powershell
py -3.12 -m venv .venv
```

### 4. Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 6. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Modify the `.env` file according to your preferences.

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

Never commit actual API keys or private environment files to GitHub.

Language, voice and wake-word settings are currently configuration foundations for upcoming features.

### 7. Launch AURIX

```powershell
python main.py
```

## Example Interaction

```text
=============================================
                 A U R I X

Autonomous Unified Response and
Intelligence eXecutive

Version: 0.3.0
Architecture: Hybrid
Security: Enabled
Status: Operational
=============================================

AURIX: Good evening, Sir.
       AURIX is online and ready.

You: who are you

AURIX: I am AURIX, your personal intelligent
       assistant. Currently under development,
       but already quite ambitious.

You: version

AURIX: AURIX version 0.3.0

You: hello

AURIX: Good evening, Sir.
       AURIX is online and ready.

You: exit

AURIX: Going offline, Sir.
       Try not to break anything without me.
```

## Available Commands

| Command | Description |
|---|---|
| hello | Personalised greeting |
| who are you | Assistant introduction |
| cpu | CPU utilisation |
| ram | RAM utilisation and memory information |
| battery | Battery and charging status |
| disk | Storage information |
| system status | Complete system report |
| time | Current time |
| date | Current date |
| uptime | System uptime |
| version | Assistant version |
| help | Display available commands |
| exit | Close the assistant |

Commands support case-insensitive input, whitespace normalisation and registered aliases.

## Automated Testing

AURIX uses pytest to validate its functionality, configuration management, command routing, logging and security infrastructure.

| Test Module | Test Cases |
|---|---:|
| Assistant | 20 |
| Command Registry | 17 |
| Configuration | 10 |
| Security | 15 |
| Logging | 5 |
| Total | 67 |

The test suite includes:

- Command registration and execution.
- Alias resolution.
- Duplicate command prevention.
- Invalid input handling.
- Handler failure recovery.
- Configuration validation.
- Environment variable loading.
- API key representation protection.
- Permission evaluation.
- Restricted command enforcement.
- Allowlist enforcement.
- Confirmation failure handling.
- Mock-based handler verification.
- Log file generation.
- Logging severity filtering.
- Rotating file handler configuration.

Run the complete test suite:

```powershell
python -m pytest -q
```

Run tests with detailed output:

```powershell
python -m pytest -v
```

## Development Roadmap

### Stage 1 — Core Foundation

- [x] Day 1: Project setup and initial assistant
- [x] Day 2: Modular command registry and routing
- [x] Day 3: Security, configuration and logging

### Stage 2 — Voice Intelligence

- [ ] Day 4: Microphone and audio processing
- [ ] Day 5: Multilingual speech recognition
- [ ] Day 6: Female voice synthesis and offline fallback
- [ ] Day 7: Wake-word detection and conversation loop

### Stage 3 — Machine Learning Intelligence

- [ ] Day 8: Multilingual intent dataset
- [ ] Day 9: Classical ML intent classification
- [ ] Day 10: Entity extraction and confidence scoring
- [ ] Day 11: Hybrid intelligence and contextual understanding

### Stage 4 — Desktop Automation

- [ ] Day 12: Application and window management
- [ ] Day 13: File and directory management
- [ ] Day 14: Operating system controls
- [ ] Day 15: Browser and hardware integration

### Stage 5 — Memory and Personality

- [ ] Day 16: SQLite-based persistent memory
- [ ] Day 17: Advanced personality and humour
- [ ] Day 18: Proactive intelligent suggestions

### Stage 6 — Graphical Interface

- [ ] Day 19: Desktop graphical user interface
- [ ] Day 20: Animated assistant core and voice visualisation

### Stage 7 — Final Integration

- [ ] Day 21: Complete system integration
- [ ] Day 22: Advanced testing and security hardening
- [ ] Day 23: Performance optimisation
- [ ] Day 24: Documentation, demonstration and final release

## Long-Term Vision

AURIX aims to evolve into a personalised AI desktop assistant with:

- English, Hindi and Hinglish communication.
- Natural female voice interaction.
- Hybrid online and offline intelligence.
- Classical machine learning-based intent recognition.
- Context-aware conversations.
- Persistent personalised memory.
- Secure desktop automation.
- Intelligent task recommendations.
- Proactive system monitoring.
- Customisable personality and humour.
- Interactive graphical interface.
- Extensible command and plugin architecture.

## Version History

| Version | Release | Description |
|---|---|---|
| v0.1.0 | December 3, 2026 | Initial assistant, personality and system monitoring |
| v0.2.0 | December 4, 2026 | Modular command registry, aliases and routing |
| v0.3.0 | December 5, 2026 | Security engine, environment configuration, logging and automated testing |

## Design Principles

- Modularity
- Separation of concerns
- Single Responsibility Principle
- Dependency injection
- Principle of least privilege
- Secure-by-default architecture
- Fail-closed security
- Test-driven reliability
- Privacy-conscious development
- Extensibility and maintainability

## Author

**Kunwar Surya Pratap Singh Rathore**

B.Tech — Smart Manufacturing  
Indian Institute of Information Technology, Design and Manufacturing, Jabalpur

Interests: Artificial Intelligence, Machine Learning, Software Engineering, Competitive Programming and Intelligent Automation.

GitHub: [suryapsrathore339-hue](https://github.com/suryapsrathore339-hue)

## Project Status

AURIX is currently under active development as a 24-day intensive AI engineering project.

The project focuses on building a functional intelligent assistant from the ground up while applying professional software engineering, machine learning, security and automation principles.

---

**AURIX — Intelligence with Personality.**