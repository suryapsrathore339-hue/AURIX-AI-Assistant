# AURIX

**Autonomous Unified Response and Intelligence eXecutive**

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Version](https://img.shields.io/badge/Version-0.2.0-green)
![Architecture](https://img.shields.io/badge/Architecture-Hybrid-purple)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)

A modular personal desktop assistant built with Python, designed to integrate system automation, classical machine learning, multilingual voice interaction and contextual intelligence.

## Current Features — v0.2.0

### Core Intelligence Engine

- Dynamic command registration and execution
- Dictionary-based command routing
- Canonical intent mapping and command aliases
- Category-based command organisation
- Immutable command metadata
- Modular command handlers
- Automatically generated help menu
- Case-insensitive command recognition
- Input normalisation and validation

### System Monitoring

- Real-time CPU monitoring
- RAM utilisation and memory information
- Battery and charging status
- Disk and storage monitoring
- Complete system information retrieval
- System uptime monitoring

### Personality and Utilities

- Interactive terminal interface
- Witty personality engine
- Time-based personalised greetings
- Date and time utilities
- Graceful unknown command responses

### Reliability

- Custom exception hierarchy
- Exception chaining
- Graceful command failure recovery
- Centralised configuration
- Automated testing suite with 37 test cases

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core development |
| Psutil | System monitoring |
| Rich | Interactive terminal interface |
| Pytest | Automated testing |
| Python-dotenv | Environment configuration |
| Git and GitHub | Version control |

## Project Architecture

```text
AURIX-AI-Assistant/
├── aurix/
│   ├── core/
│   │   ├── assistant.py
│   │   ├── command.py
│   │   ├── router.py
│   │   └── exceptions.py
│   ├── handlers/
│   │   ├── personality.py
│   │   ├── system.py
│   │   └── utility.py
│   ├── automation/
│   │   └── system.py
│   ├── personality/
│   │   └── responses.py
│   └── config.py
├── tests/
│   ├── test_assistant.py
│   └── test_router.py
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

Clone the repository:

```bash
git clone https://github.com/suryapsrathore339-hue/AURIX-AI-Assistant.git
cd AURIX-AI-Assistant
```

Create a virtual environment using Python 3.12:

```powershell
py -3.12 -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Launch AURIX:

```bash
python main.py
```

## Available Commands

| Command | Description |
|---|---|
| hello | Greet the user |
| who are you | Introduce AURIX |
| cpu | Check CPU utilisation |
| ram | Check RAM utilisation |
| battery | Display battery status |
| disk | Check storage utilisation |
| system status | Display complete system report |
| time | Display current time |
| date | Display current date |
| uptime | Display system uptime |
| help | List available commands |
| version | Display current version |
| exit | Shut down AURIX |

Multiple aliases are supported for registered commands.

## Testing

Run the complete automated testing suite:

```bash
python -m pytest -v
```

Test coverage includes command routing, alias resolution, duplicate validation, metadata retrieval, input validation, exception handling and backward compatibility.

## Development Roadmap

- [x] Day 1 — Core architecture and system monitoring
- [x] Day 2 — Modular command routing and intelligence engine
- [ ] Day 3 — Configuration, logging and security
- [ ] Days 4–7 — Multilingual voice intelligence
- [ ] Days 8–11 — Classical machine learning and NLP
- [ ] Days 12–15 — Desktop automation
- [ ] Days 16–18 — Contextual memory and personality
- [ ] Days 19–20 — Interactive GUI and animation
- [ ] Days 21–24 — Integration, optimisation and release

## Planned Features

- Female voice assistant
- Hindi, English and Hinglish interaction
- Wake-word detection
- Classical ML-based intent classification
- Natural language command understanding
- Secure desktop automation
- Persistent contextual memory
- Hybrid online and offline intelligence
- Proactive system suggestions
- Interactive desktop GUI
- Animated assistant interface

## Version History

| Version | Milestone |
|---|---|
| v0.1.0 | Initial architecture and system monitoring |
| v0.2.0 | Modular intelligence engine and fault tolerance |

## Development Status

Under active development as part of a 24-day AI assistant engineering project.

The project aims to build a secure, extensible and intelligent personal desktop assistant by combining software engineering, classical machine learning, natural language processing and system automation.

## Author

**Surya Pratap Singh Rathore**

B.Tech — Smart Manufacturing

IIITDM Jabalpur

[GitHub Profile](https://github.com/suryapsrathore339-hue)