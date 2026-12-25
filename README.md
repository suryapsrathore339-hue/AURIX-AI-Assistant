<div align="center">

# A U R I X

### Autonomous Unified Response and Intelligence eXecutive

**Intelligence engineered for interaction.**

![Version](https://img.shields.io/badge/version-1.0.0-0f766e?style=for-the-badge)
![Platform](https://img.shields.io/badge/Windows-x64-2563eb?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge)
![Tests](https://img.shields.io/badge/tests-2402%20passed-15803d?style=for-the-badge)

![Qt](https://img.shields.io/badge/Desktop-PySide6-41CD52)
![ML](https://img.shields.io/badge/ML-scikit--learn-F7931E)
![Inference](https://img.shields.io/badge/Local%20AI-Ollama-334155)
![Speech](https://img.shields.io/badge/Speech-Whisper-64748b)

[Installation](#installation) · [Demonstration](#application-demonstration) · [Architecture](#system-architecture) · [Benchmarks](#final-release-validation-v100) · [Version history](#version-history)

<img src="docs/media/aurix-desktop.webp" alt="AURIX desktop conversation interface with animated avatar" width="900" />

*Actual development application screenshot; the v1.0.0 interface retains this design.*

</div>

## Application Demonstration

The Windows desktop application was installed and successfully launched on the development machine on 25 December 2026. The screenshot above shows the actual conversation interface.

<div align="center">

[![Watch the AURIX v1.0.0 demonstration](docs/media/aurix-desktop.webp)](https://github.com/suryapsrathore339-hue/AURIX-AI-Assistant/releases/download/v1.0.0/AURIX_v1.0.0_Demo.mp4)

[![Watch demonstration](https://img.shields.io/badge/Watch-AURIX%20v1.0.0%20Demo-0f766e?style=for-the-badge&logo=github)](https://github.com/suryapsrathore339-hue/AURIX-AI-Assistant/releases/download/v1.0.0/AURIX_v1.0.0_Demo.mp4)

**Actual Windows desktop recording · 2 min 49 sec · MP4 with audio**

</div>

The demonstration is distributed as a v1.0.0 release asset. Click the preview or badge to open or download the recording once the release is published.

## Release at a Glance

| Release metric | Observed result |
|---|---:|
| Regression tests | **2,402 passed**, 3 skipped |
| Subtests | **708 passed** |
| Acceptance requests | **270** |
| Automatic acceptance checks | **50 PASS**, 220 REVIEW, 0 FAIL |
| Mean benchmark response time | **2.28 s** |
| Windows executable smoke test | Exit code 0 |
| Installed executable integrity | SHA-256 matches built executable |
| Release date | 25 December 2026 |

The acceptance benchmark is not a factual accuracy score. Generated responses marked REVIEW require human assessment. The release is a personal engineering project validated on one development laptop, not a certified production security product.

## Overview

AURIX (Autonomous Unified Response and Intelligence eXecutive) is a modular, intelligent desktop assistant designed to provide natural voice interaction, system monitoring, multilingual intent recognition, secure command execution and contextual assistance.

The project aims to develop a hybrid AI assistant that combines local processing, classical machine learning, deep learning-based speech intelligence and desktop automation while maintaining user privacy and system security.

AURIX v1.0.0 completes the initial development cycle, bringing the existing modular intelligence engine into an installed Windows desktop application. The engineering history below preserves the experimental evaluation and optimization work that led to this release.

**Current Version:** 1.0.0 — Desktop Intelligence and Windows Deployment

## Project Objectives

- Develop an intelligent and interactive personal desktop assistant.
- Enable natural voice-based human-computer interaction.
- Implement custom wake word detection.
- Support English, Hindi and Hinglish interaction.
- Integrate classical machine learning for intent classification.
- Optimize inference latency and computational efficiency.
- Enable secure desktop and application automation.
- Develop contextual memory and personalized responses.
- Minimize dependence on external cloud services.
- Maintain a scalable and testable software architecture.

## Current Features

Sections 1–21 document the feature evolution through v0.19.0; version-specific defaults and limitations are historical where superseded by section 22.

### 1. Core Assistant Engine

- Modular command processing architecture.
- Command registration and routing.
- Command aliases and normalization.
- Structured exception handling.
- Configurable assistant personality.
- Interactive terminal interface.
- Deterministic command execution.
- Experimental machine learning-based command suggestions.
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
- Separation of ML predictions from command execution.
- Read-only restrictions for ML-generated command suggestions.
- Fail-closed handling of classifier errors.

The machine learning layer cannot directly execute commands or bypass the existing security architecture.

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

The terminal baseline uses Whisper Base; the desktop preference defaults to Whisper Small and supports Base or Small.

### 6. Text-to-Speech

AURIX supports both offline and online speech synthesis.

#### Offline Speech Synthesis

- Native Windows Runtime (WinRT) speech synthesis through a local Windows PowerShell 5.1 helper.
- Reusable WinRT worker for reduced warm synthesis latency; one-shot WinRT remains available for comparison.
- Native Windows SAPI5 fallback for synthesis failures before playback.
- Indian English (Heera) and Hindi (Kalpana) voice preference when installed and compatible with configuration.
- WAV validation and synchronous in-memory playback compatible with Python 3.12.
- Female voice preference.
- Configurable speech rate and volume.
- Local speech generation.
- No internet connection required.

#### Online Speech Synthesis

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

### 10. Multilingual Machine Learning Intent Intelligence

Introduced in version 0.8.0.

AURIX incorporates a classical machine learning pipeline designed to identify user intent from natural language requests in English, Hindi and Hinglish.

Unlike deterministic command matching, the ML intelligence layer attempts to recognize variations in user expressions, sentence structures, spelling and multilingual phrasing.

#### Supported Capabilities

- Natural language intent classification.
- English, Hindi and Hinglish text processing.
- Word-level and character-level feature extraction.
- Hybrid TF-IDF representation.
- Two-stage intent classification.
- Out-of-scope request detection.
- Context-aware input filtering.
- Confidence-based prediction rejection.
- Decision-margin-based ambiguity detection.
- Lazy model initialization.
- Local CPU-based inference.
- Secure command suggestions.
- Graceful fallback when classification fails.

The ML intelligence layer is experimental, disabled by default and restricted to command suggestions.

### 11. Hybrid Intelligence and Context Awareness

Introduced in version 0.9.0.

- Multilingual entity extraction for applications, system resources, filenames, percentages, durations and references.
- Immutable structured intents with source, disposition, entities and optional classifier scores.
- Unified routing across deterministic commands, contextual follow-ups, speech recovery and ML suggestions.
- Short-term, in-memory context with a default capacity of 10 entries and a 120-second expiration period.
- Context records only successful eligible deterministic read-only system commands.
- Session isolation and cleanup on normal termination and exceptions.
- Lightweight text normalization and linguistic guards without importing ML dependencies.
- Backward-compatible normalization interfaces for existing serialized V4 models.

Contextual intelligence is experimental and disabled by default. Entity extraction does not authorize actions. Contextual suggestions require a separate explicit registered command before execution.

### 12. Secure Desktop Automation (v0.10.0)

- Immutable allowlisted application registry with normalized aliases.
- Executable discovery through approved installation locations, with cached paths revalidated before use.
- Application launching without shell execution or arbitrary command arguments.
- Two-stage process discovery using name-based hash lookup followed by detailed identity verification for candidates.
- Window inventory and focus, minimize, maximize, restore and graceful close requests for supported applications.
- Explicit confirmation for close requests, protected application restrictions and rejection of ambiguous window selections.
- Forty additional canonical commands: eight launch commands, thirty window commands and two inventory commands.
- Deterministic execution through the existing permission manager; ML suggestions remain limited to the original read-only intent mapping.

Supported application registry: Chrome, Notepad, Calculator, VS Code, Edge, Firefox, File Explorer and Task Manager. Availability depends on installation and process identity verification. File Explorer and Task Manager are protected from window manipulation. Packaged Calculator window identification is not fully supported.

### 13. File and Directory Intelligence (v0.11.0)

- Explicitly authorized local directory roots; access disabled when no roots are configured.
- Strict typed command grammar preserving filename capitalization, with quoted paths for file operations.
- Recursive filename and extension discovery, recent-file and size-based ranking, and bounded file listing.
- File metadata, approved document opening, directory creation, copying, moving and renaming.
- Full path validation, protected-component filtering, symbolic-link and reparse-point restrictions, and hard-link rejection.
- Explicit confirmation for filesystem modifications; no overwrite or permanent deletion support.
- Bounded traversal and top-K ranking with final candidate revalidation.
- Filesystem commands are handled through a separate deterministic typed-input path before hybrid routing; ML and voice cannot directly invoke this handler.

This is a local-first development feature, not a production-grade filesystem sandbox.

### 14. System Control Intelligence (v0.12.0)

- Native Windows Core Audio volume and mute control through Pycaw, with readback verification.
- Internal display brightness control through WMI, with bounded polling for delayed hardware updates.
- Battery capacity, health, cycle count, charging state and runtime estimates, where supported by hardware telemetry.
- CPU, RAM, swap, disk and top-memory-consumer diagnostics.
- Fresh PDH process discovery and counter collection, with WMI and psutil fallbacks and bounded top-K ranking.
- Strict deterministic English command grammar; modifications require explicitly typed input.
- Lock, sleep, restart and shutdown are confirmation-gated simulations only; no actual power action is executed.

The new commands are handled separately from ML suggestions. Hardware access is best-effort and does not require model initialization.

### 15. Browser Automation and Hardware Intelligence (v0.13.0)

- Deterministic typed-only browser navigation with seven registered destinations, HTTPS URL validation and explicit confirmation for custom URLs and searches.
- Read-only processor, GPU, RAM, motherboard, BIOS, storage and computer inventories; fresh NVIDIA telemetry.
- Static hardware cache with a 300-second TTL and explicit refresh; failed queries are not cached.
- Native SetupAPI USB/input inventory with WMI fallback, PortAudio endpoints, display modes and network link status.
- Concise summaries and optional detailed output; no new dependencies required for this release.

### 16. Persistent Memory Intelligence (v0.14.0)

- Opt-in local SQLite storage for explicitly supplied facts and preferences.
- Persistent recall across application restarts; case-insensitive keys and case-preserving Unicode values.
- Create, recall, list, update, forget, exact-key and prefix retrieval.
- FTS5 literal keyword search with weighted BM25 ranking, deterministic key tie-breaking, bounded query work and result limits.
- Transactional record/index synchronization, schema migrations and revision/generation checks for concurrent record changes.
- Typed-only command provenance; explicit confirmation for all modifications, with a 60-second confirmation window.
- Reserved memory commands bypass ML inference, speech recovery and contextual command resolution.
- Local literal text presentation without normal TTS response handling.
- Explicit structural and FTS5 integrity verification for trusted maintenance code; no automatic repair.
- No automatic conversation recording, credential vault, or encryption. Sensitive-pattern screening is best effort.

### 17. Adaptive Personality and Personal Context Intelligence (v0.15.0)

- Eight independently configurable communication preferences: address, language, tone, humor, detail, proactive suggestion style, relationship and correction style.
- Persistent, explicitly confirmed profile changes stored in the existing local SQLite memory database; one batched exact-key read for profile snapshots.
- Contextual forms of address, including casual and formal greetings; bounded English, Hindi and Hinglish templates with exact supported social phrases.
- Situation-aware communication policy and rotating original humor, with thread-safe session-wide cooldowns and suppression in private, formal, warning and critical situations.
- Constructive correction prompts; technical content, permission requests and security warnings are preserved by the policy engine.
- Explicit, typed-only personal context retrieval with fixed topic/field allowlists, lexical relevance, ambiguity abstention, bounded results, memory opt-outs and duplicate suppression.
- Pre-confirmation expected-record checks and existing post-confirmation revision/generation checks protect preference updates and resets against concurrent changes.
- Profile and context management responses remain local text only. Bounded trusted social replies can be spoken offline (v0.16.0); no ML/automation fallback for reserved commands.
- All personalization features are opt-in. No new dependencies, external model, background monitoring or automatic execution introduced.

Response detail and proactive preferences are exposed by the policy engine for future consumers; the current assistant does not automatically shorten arbitrary responses, proactively recommend actions or perform general-purpose reasoning. The original personality, automation and system commands remain available outside the limited typed personalization routes; v0.17.0 adds a separate advisory generative path.

### 18. Multilingual Voice and Conversational Intelligence (v0.16.0)

- Distinct response provenance: trusted social templates may use offline TTS; memory/profile/context responses remain text only, including when the online switch is enabled.
- Conservative English, Devanagari Hindi and Roman Hinglish detection using lexical and grammatical signals.
- Speech-only normalization of known Roman Hindi vocabulary; visible response text and protected technical tokens remain unchanged.
- Exact allowlist of 62 social phrases across greeting, casual conversation, gratitude, correction and readiness. Three original response variants per language/intent (45 templates), selected with bounded, synchronized session counters.
- Local WinRT synthesis in a fixed PowerShell helper via structured stdin/stdout JSON, without dynamic execution of speech text, registry edits, new dependencies or administrator privileges for operation.
- Native Indian female voices verified on the Windows development laptop; one-shot and persistent synthesis use the same language-aware voice selection.
- Persistent worker serializes requests, validates WAV output, bounds I/O waits, recovers from failed workers and releases the child process on shutdown. SAPI fallback is limited to pre-playback synthesis failures; failed playback is not replayed.
- Python 3.12-compatible synchronous in-memory playback without a newer-version winsound flag.
- No general-purpose LLM reasoning, unrestricted translation, spoken personalization access, task history retention or neural-style emotional delivery introduced.

### 19. Local Generative Intelligence (introduced in v0.17.0)

- Opt-in, typed-only advisory conversation through a local Ollama service at the fixed loopback endpoint `127.0.0.1:11434`. The v0.18.0 release adds separately enabled ephemeral multi-turn context.
- Primary model: Qwen3.5 4B Q4_K_M; Qwen3 4B Q4_K_M also supported by explicit provider configuration. Model weights and Ollama are external prerequisites, not bundled.
- Existing deterministic handlers, recognized commands, read-only suggestions and clarifications retain priority. A conservative admission filter selects eligible conversational questions; `/ask QUESTION` provides an explicit advisory path.
- The validated language preference enum can influence the generated prompt. When separately enabled, selected successful advisory conversation pairs are included. No persistent memory/profile records, system telemetry, external tools or automatic personal context are sent.
- Model output is displayed as advisory text and may be spoken through the existing offline TTS path. Generated text cannot execute registered actions.
- Bounded context (4096 tokens by default), output budget (384), model residency (5 minutes by default, configurable 0–15), streamed transport with buffered presentation, and malformed/incomplete response handling. Socket timeouts and elapsed checks are not an absolute deadline.
- Natural language and supportive communication prompts are experimental; they do not guarantee accuracy, language fidelity, emotional understanding or natural pronunciation.
- A 14-case AI-assisted synthetic multilingual evaluation seed and reproducible local benchmark begin the process of human-reviewed response quality evaluation. No model training or independent quality-validation claim.

### 20. Contextual Reasoning and Executive Intelligence (v0.18.0)

- Opt-in generative working memory is separate from the native intent context and persistent SQLite memory. At most six successful user/assistant pairs, 4096 UTF-8 bytes including per-pair overhead, and a 15-minute inactivity expiry checked on access. No disk persistence.
- Context selection uses Unicode-aware lexical overlap (question weight 3, answer weight 1), recency tie-breaking and latest-turn anchors for supported continuations/rewrites. Up to three whole pairs are selected in chronological order within the prompt history budget (up to 2048 bytes, lower when configured context is smaller). No semantic/coreference accuracy claim.
- Native operations, protected content, rejected requests, and spoken input invalidate the advisory context according to the bounded conversation policy. Typed `/chat status` and `/chat clear` expose status and clearing. Terminal controls not dispatched to the assistant and external server/terminal state are outside this guarantee.
- Seven read-only executive tool descriptors support CPU, memory, disk, battery, GPU, process RSS and combined resource diagnostics. Narrow typed diagnostic admission; at most three tools per validated plan; independent scope and coverage checks before native execution.
- Deterministic plans by default; optional local model selection only for supported performance diagnostics, using fixed scope metadata rather than personal text or telemetry. Invalid/missing model output falls back to the trusted deterministic plan. No model-executed tool calls.
- The executor reuses existing psutil, native PDH, battery and hardware providers. It shares one resource snapshot within an execution, preserves the existing 100 ms fresh CPU sample, and reports partial/unavailable readings without inventing zeros.
- Concise English/Hinglish diagnostic templates prioritize observed readings, heuristic warnings, practical investigation and uncertainty. Explicit `detailed` requests preserve full selected evidence. No telemetry is sent to the model; diagnostic replies use local-only speech provenance.
- No automated fixes, arbitrary commands, destructive operations, spoken diagnostic authorization or persistent diagnostic follow-up session. Thresholds are not validated root-cause predictions. No new Python dependencies.

### 21. Affect-aware dialogue and grounded communication (v0.19.0)

- Bounded, deterministic English, Hindi and Hinglish text cue recognition with explicit, situational, ambiguous and absent evidence labels; tentative sarcasm indicators and abstention for conflicting signals.
- Stateless affect-informed advisory prompt guidance, using the existing opt-in local generative route; no additional model call, diagnosis, background emotion monitoring or persistent emotion profile.
- Respectful address normalization, constructive feedback, situational humor restraint and clarification when information is missing. Other communication preferences are not yet fully wired into generative prompts.
- Exact supported task-progress forms use validated counts and deterministic local rendering, including completion percentage and remaining tasks. A narrowly supported follow-up can use the immediately preceding user report in optional temporary context. Missing context requests clarification.
- Expanded speech-only Roman Hindi lexical normalization and WinRT Hindi technical vocabulary pronunciation map. Display text and memory remain unchanged. English speech is unchanged by the new phonetic layer.
- No new dependencies, additional model weights, tool permissions or automatic actions. General advisory replies remain generated and may contain factual and linguistic mistakes.
- AI-assisted synthetic regression seed (58 cases) in `datasets/aurix_affect/phase2_seed.jsonl`; not an independently labelled benchmark, not model training data, and not evidence of human emotion recognition accuracy.

### 22. Desktop Intelligence and Windows Deployment (v1.0.0)

- PySide6 desktop interface with Conversation, System and Settings views, dark/light themes and a bounded temporary transcript.
- Animated avatar with speech-amplitude-driven mouth movement; this is not phoneme-level lip synchronization.
- Background command processing, push-to-talk interaction, optional local wake monitoring and configurable spoken replies.
- Persistent desktop preferences via QSettings, microphone selection, tray integration and optional startup shortcut.
- Local generative advisory conversation for eligible desktop typed and spoken requests; typed follow-ups use bounded temporary context, while spoken advisory requests clear that context.
- Deterministic identity and privacy responses, topic-specific technical prompt checks and a bounded retry for length-truncated generation.
- Native operations retain deterministic authorization; generated text cannot execute commands.
- PyInstaller one-directory Windows executable and Inno Setup per-user installer, with Start menu, desktop shortcut and uninstall entry.

## Machine Learning Architecture

### 1. Dataset Engineering

A multilingual dataset was developed specifically for AURIX's supported command taxonomy.

The dataset engineering pipeline incorporates:

- Intent-specific vocabulary generation.
- Multilingual sentence templates.
- Natural language paraphrasing.
- Character-level spelling variations.
- Hard-negative examples.
- Contextually similar unsupported requests.
- Positive-negative contrastive examples.
- Duplicate removal.
- Conflicting-label detection.
- Group-aware dataset splitting.
- Exact normalized text overlap checks.

### Dataset Evolution

| Dataset | Training Samples |
|---|---:|
| Initial training dataset | 1,891 |
| Enriched training dataset | 3,617 |
| Contrastively enriched V4 dataset | 3,742 |

The original dataset contained 2,650 samples before training, validation and test splitting.

The final V4 training dataset contains 2,357 supported-intent examples and 1,385 unknown-intent examples.

The datasets are primarily synthetically generated and manually authored. Additional real-world user data is required to establish broader generalization.

### 2. Supported Intent Taxonomy

The ML classifier supports 12 command intents and an additional unknown category.

| Intent | Registered Command |
|---|---|
| system.battery | battery |
| system.cpu | cpu |
| system.ram | ram |
| system.disk | disk |
| system.info | system status |
| system.uptime | uptime |
| utility.time | time |
| utility.date | date |
| personality.greeting | hello |
| personality.identity | who are you |
| assistant.help | help |
| assistant.version | version |
| unknown | No command suggestion |

### 3. Feature Engineering

The feature extraction pipeline uses Term Frequency-Inverse Document Frequency (TF-IDF).

The final model combines:

- Word-level unigrams and bigrams.
- Character-level n-grams ranging from 3 to 5 characters.
- Unicode text normalization.
- Case normalization.
- Punctuation normalization.
- Whitespace normalization.
- Sparse feature representation.
- Sublinear term-frequency scaling.
- L2 normalization.

The character-dominant hybrid representation improves the development model's handling of spelling variations and multilingual expressions.

| Feature Component | Configuration |
|---|---|
| Word n-gram range | 1–2 |
| Character n-gram range | 3–5 |
| Word feature weight | 1.0 |
| Character feature weight | 2.0 |
| Word features | 5,000 |
| Character features | 7,767 |
| Total feature dimensions | 12,767 |
| Representation | Sparse TF-IDF |

### 4. Two-Stage Classification

The V4 intelligence architecture separates request scope detection from supported-intent classification.

#### Stage 1 — Scope Classification

A Logistic Regression classifier determines whether the request belongs to AURIX's supported command domain.

Requests that fail the scope probability threshold are rejected before intent selection.

#### Stage 2 — Intent Classification

A Linear Support Vector Machine identifies the most likely supported intent.

The classifier evaluates:

- Highest decision score.
- Second-highest decision score.
- Difference between the two scores.
- Configured rejection thresholds.

Predictions with insufficient scores or ambiguous decision margins are rejected.

The Linear SVM decision scores are not calibrated probabilities.

### ML Processing Pipeline

```text
               Natural Language Input
                         |
                Text Normalization
                         |
                  Context Guard
                         |
              Hybrid TF-IDF Features
                         |
               Scope Classification
              Logistic Regression
                         |
              Scope Threshold Check
                  /             \
             Rejected          Accepted
                 |                 |
              Unknown       Intent Classifier
                               Linear SVM
                                   |
                         Score and Margin Check
                            /              \
                       Rejected          Accepted
                           |                 |
                        Unknown       Intent Mapping
                                             |
                                    Registered Command
                                      Permission Check
                                             |
                                      Command Suggestion
                                             |
                                    Explicit User Request
                                             |
                                      Deterministic Router
```

The ML classifier does not directly execute system commands.

### 5. Context Guard

A deterministic context guard operates before machine learning inference.

The guard attempts to identify:

- Negated requests.
- Unsupported system operations.
- Potentially destructive commands.
- Educational and explanatory questions.
- Commercial queries.
- Weather-related requests.
- Ambiguous multi-intent requests.
- Invalid or empty inputs.

The context guard provides an additional filtering layer but is not a complete semantic security mechanism.

### 6. Model Optimization

Multiple machine learning architectures and hyperparameter configurations were evaluated during development.

Feature architectures evaluated:

- Word-only TF-IDF.
- Character-only TF-IDF.
- Equally weighted hybrid TF-IDF.
- Word-dominant hybrid TF-IDF.
- Character-dominant hybrid TF-IDF.

Classification algorithms evaluated:

- Logistic Regression.
- Class-weighted Logistic Regression.
- Linear Support Vector Machine.
- Class-weighted Linear Support Vector Machine.
- Two-stage Logistic Regression and Linear SVM.

Optimization strategies included:

- Hyperparameter search.
- Feature architecture comparison.
- Confidence threshold optimization.
- Decision-margin optimization.
- Hard-negative dataset enrichment.
- Contrastive example generation.
- Vectorized threshold evaluation.
- Shared feature extraction.
- Reuse of trained classifier configurations.
- Model compression.
- Lazy model loading.

Across the Day 10 development experiments, 25,306 threshold configurations were evaluated.

The final V4 optimization stage evaluated 45 combined model configurations and 10,395 threshold configurations.

### Final V4 Model Configuration

| Parameter | Configuration |
|---|---|
| Model version | 4.0-experimental |
| Training samples | 3,742 |
| Supported intents | 12 |
| Feature architecture | Character-dominant hybrid TF-IDF |
| Feature dimensions | 12,767 |
| Scope classifier | Logistic Regression |
| Scope regularization parameter C | 1.0 |
| Intent classifier | Linear SVM |
| Intent regularization parameter C | 0.5 |
| Scope probability threshold | 0.60 |
| Intent decision score threshold | -1.0 |
| Decision margin threshold | 0.40 |
| Context guard | Guard V2 |
| Model serialization | Joblib |
| Model size | 561.70 KiB |
| Execution policy | Suggestion-only |
| Default activation | Disabled |

## Machine Learning Performance Benchmarks

### Development Model Comparison

The following models were evaluated on a common 300-sample benchmark containing 180 supported requests and 120 unknown requests.

| Metric | V2 | V3 | V4 |
|---|---:|---:|---:|
| Overall accuracy | 85.33% | 85.33% | 87.67% |
| Macro F1-score | 86.90% | 86.72% | 88.96% |
| Supported-intent accuracy | 86.67% | 85.00% | 86.11% |
| Unknown-request rejection | 83.33% | 85.83% | 90.00% |
| False acceptances | 20 | 17 | 12 |
| False rejections | 23 | 26 | 25 |
| Incorrect supported-intent predictions | 1 | 1 | 0 |

### Observed Improvements

Compared with V2, the final V4 development model achieved:

- 2.34 percentage-point improvement in overall accuracy.
- Approximately 2.06 percentage-point improvement in macro F1-score.
- 6.67 percentage-point improvement in unknown-request rejection.
- 40% reduction in false acceptances.
- Zero incorrect supported-intent classifications on the benchmark.

These improvements reflect combined changes to the dataset, model architecture and rejection thresholds.

They cannot be attributed exclusively to a single optimization technique.

### V4 Evaluation Results

| Metric | Validation | Challenge | Development |
|---|---:|---:|---:|
| Samples | 380 | 66 | 300 |
| Accuracy | 98.95% | 89.39% | 87.67% |
| Macro F1-score | 97.80% | 88.41% | 88.96% |
| Supported-intent accuracy | 98.35% | 86.11% | 86.11% |
| Unknown-request rejection | 100% | 93.33% | 90.00% |

The 300-sample benchmark was initially used as a holdout for V2. It was subsequently used during V3 and V4 development and therefore no longer represents an independent holdout for those models.

A fresh independent evaluation is required before making production-level reliability claims.

### Runtime Performance (v0.8.0 baseline)

The V4 runtime benchmark evaluated 300 unique requests across five repeated runs, producing 1,500 predictions.

| Metric | Result |
|---|---:|
| Unique benchmark requests | 300 |
| Total predictions | 1,500 |
| Model loading time | 93.50 ms |
| Mean inference latency | 1.1119 ms |
| Median inference latency | 1.0519 ms |
| P95 inference latency | 1.4593 ms |
| P99 inference latency | 2.0719 ms |
| Maximum observed latency | 3.3156 ms |
| Estimated serial throughput | 899.36 predictions/s |
| Model size | 561.70 KiB |

### Language-wise Runtime Performance

| Language | Mean Latency | P95 Latency |
|---|---:|---:|
| English | 1.1010 ms | 1.4070 ms |
| Hindi | 1.1164 ms | 1.5343 ms |
| Hinglish | 1.1184 ms | 1.4789 ms |

The runtime benchmark measures local text-classification performance, including context filtering and feature extraction.

It does not include speech recognition, speech synthesis, user interaction or command execution latency.

The throughput figure is estimated from mean serial inference latency and does not represent measured concurrent server throughput.

### Development Hardware

| Component | Specification |
|---|---|
| Development platform | Lenovo LOQ |
| Operating system | Windows 11 |
| RAM | 16 GB |
| GPU | NVIDIA GeForce RTX 3050 |
| ML inference | CPU |
| Python version | 3.12.10 |

### Model Release Policy

The final V4 model achieved 90% unknown-request rejection on the development benchmark against a target of 95%.

The target was not fully achieved.

Consequently:

- ML intelligence remains experimental.
- ML intelligence is disabled by default.
- Predictions are restricted to read-only command suggestions.
- Sensitive and restricted commands cannot be suggested.
- Predictions cannot directly execute registered handlers.
- Independent evaluation remains a future development objective.

## Hybrid Routing Performance (v0.9.0)

Measured on the development machine using 500 repeated routing requests per category.

| Route | First request (ms) | Median (ms) | P95 (ms) |
|---|---:|---:|---:|
| Deterministic | 0.105 | 0.084 | 0.102 |
| Context | 3.266 | 0.134 | 0.163 |
| Guard rejection | 0.134 | 0.086 | 0.106 |
| ML | 1543.960 | 1.466 | 2.114 |

Context cold-start latency decreased from 1352.977 ms to 3.266 ms (approximately 414x speedup). Heavy ML imports are deferred until needed, shifting initialization overhead to the first ML request. Standalone guard import measured 24.830 ms, above the original 20 ms target. Earlier import profiling measured 1479.420 ms using a different measurement method.

### V4 Compatibility Benchmark

| Metric | v0.9.0 result |
|---|---:|
| Unique inputs | 300 |
| Predictions | 1500 |
| Development accuracy | 87.67% |
| Model load time | 996.3 ms |
| Mean inference | 1.3162 ms |
| Median inference | 1.2521 ms |
| P95 inference | 1.7257 ms |
| P99 inference | 2.1686 ms |
| Maximum inference | 4.0693 ms |
| Estimated serial throughput | 759.77 predictions/s |
| Prediction consistency | PASS |

No model retraining was performed. The existing development benchmark is not an independent test set. Routing and classifier benchmarks exclude speech, hardware execution and response generation. Throughput is estimated, not measured concurrent capacity.

```powershell
python -m scripts.benchmark_hybrid
python -m scripts.benchmark_v4_runtime
```

## Desktop Automation Performance (v0.10.0)

The initial scanner retrieved PID, name, executable path and creation time for all processes. The optimized scanner first enumerates PID and name, filters approved candidates using a hash map, and retrieves detailed identities only for those candidates. Overall complexity remains O(N), while expensive identity queries scale with the number of candidates K. The process iterator cache is cleared on each scan to reduce stale identity information.

| Metric | Previous scanner | Optimized scanner |
|---|---:|---:|
| Uncached median (ms) | 596.3719 | 12.5448 |
| Repeated scan median (ms) | 4.1950 | 12.7704 |
| Repeated scan mean (ms) | 4.4799 | 14.5325 |
| Repeated scan P95 (ms) | 5.6131 | 17.6874 |
| Estimated serial throughput (ops/s) | 223.22 | 68.81 |

Observed uncached speedup: 47.54x; latency reduction: 97.90%. Repeated scans are approximately 3.04x slower, an accepted trade-off for fresh identity checks. The optimized benchmark reported 37 verified candidates among 327 processes. Counts are snapshots and can change between scans.

| Other component (pre-optimization) | Median (ms) | P95 (ms) |
|---|---:|---:|
| Registry lookup | 0.0004 | 0.0004 |
| Executable discovery | 0.1934 | 0.2216 |
| Installed application inventory | 1.7635 | 2.1672 |
| Verified window inventory | 5.1946 | 10.3524 |

The uncached comparison uses five measurements per implementation and the repeated comparison uses 50. These are local development measurements, not full application startup or end-to-end voice latency. Window inventory latency was not rebenchmarked after optimization. Throughput is estimated from mean serial latency.

## Filesystem Intelligence Performance (v0.11.0)

The original search algorithm resolved every matching candidate independently. Profiling nine searches attributed 9.319 of 12.672 seconds of cumulative search time (73.54%) to path resolution, with 15,858 resolver calls. The optimized algorithm validates traversed directories, filters candidates using lightweight metadata, maintains a bounded top-K heap, and fully revalidates shortlisted results before returning them. No persistent authorization cache is used.

For N entries, M matching candidates, K requested results and average path depth D, candidate-related work changes from approximately O(N + MD + M log K) to O(N + M log K + KD), excluding directory validation and operating-system costs. Failed final validations produce explicitly incomplete results rather than guaranteed replacement candidates.

| Workload | Baseline median (ms) | Optimized median (ms) | Speedup | Ranking |
|---|---:|---:|---:|---|
| PDF filter | 177.575 | 72.175 | 2.46x | PASS |
| All files | 1605.858 | 87.306 | 18.39x | PASS |
| Filename filter | 85.257 | 52.455 | 1.63x | PASS |

The comparison uses identical synthetic workloads of 5,000 files across 20 directories, alternating execution order and excluding warm-up. All-file search latency decreased by 94.56%. Ranking equivalence was observed on all three benchmark workloads, not established for every possible filesystem state.

| Additional metric | Result |
|---|---:|
| Parser median | 0.004400 ms |
| Parser mean | 0.005996 ms |
| Parser P95 | 0.012000 ms |
| Parser P99 | 0.021900 ms |
| Parser maximum | 0.761700 ms |
| Metadata median | 0.2965 ms |
| Directory creation median | 1.1086 ms |

Parser measurements cover 10,000 calls after 500 warm-up calls. Estimated serial parsing throughput is approximately 166,778 calls/s, not measured concurrent or end-to-end assistant throughput. Metadata and directory creation timings exclude human confirmation delays. All six latency targets were met on the development machine.

```powershell
python -m scripts.benchmark_filesystem_comparison
```

The baseline implementation is retained for comparison, not normal command execution.

## System Control Performance (v0.12.0)

Process profiling identified per-process metadata retrieval as the likely dominant cost. Deferring process names did not materially improve latency. Bulk WMI improved retrieval, but PDH delivered the best measured results. The integrated implementation creates a fresh query, discovers process instances, registers PID and working-set counters, collects readings and closes the query. Invalid or duplicate records trigger fallback. No persistent result cache is used.

| Exploratory provider | Top-5 median (ms) |
|---|---:|
| Original psutil | 666.3875 |
| Deferred process names | 684.3906 |
| Standard WMI | 210.2910 |
| Performance WMI | 309.7888 |
| PDH warm collection | 5.1048 |

The exploratory PDH result (130.54x relative to the exploratory psutil baseline) excludes discovery and registration. It is not the integrated speedup.

| Integrated benchmark | Baseline median (ms) | Automatic median (ms) | Automatic maximum (ms) | Median speedup |
|---|---:|---:|---:|---:|
| Top 5 | 774.4930 | 25.2765 | 192.1350 | 30.64x |
| Top 20 | 698.0033 | 25.6522 | 29.3248 | 27.21x |

PDH was selected in both integrated workloads. Median reductions were 96.74% and 96.32%, respectively. Both median targets of 100 ms were met, but the Top-5 maximum exceeded that target. Results are local development measurements, not hard real-time guarantees or full voice-command timings. Ranking uses O(N log K) time and a bounded heap; provider records and duplicate validation require additional O(N) storage.

| Other development benchmark | Median (ms) |
|---|---:|
| Audio status query | 14.69435 |
| Display status query (before polling correction) | 6.3353 |
| Battery snapshot | 29.0537 |
| Warm resource snapshot (before final hardening) | 0.3415 |
| System control parser (before final hardening) | 0.0008 |

The first resource snapshot now deliberately samples CPU for 100 ms. The earlier warm snapshot measurement does not include this interval. Hardware modification latency and query latency are distinct.

```powershell
python -m scripts.benchmark_system_processes
```

## Browser and Hardware Performance (v0.13.0)

Windows development measurements on Lenovo LOQ, Intel i5-13450HX, RTX 3050 6 GiB and 16 GiB RAM. These are local measurements, not guaranteed deadlines.

| Operation | Median (ms) | Target median (ms) |
|---|---:|---:|
| URL validation | 0.0047 | 1 |
| Warm hardware snapshot | 0.0074 | 100 |
| USB inventory (SetupAPI) | 18.7027 | 300 |
| Audio inventory | 0.1066 | 10 |
| Display inventory | 0.0079 | 10 |
| Network inventory | 5.2188 | 50 |
| Integrated parser (10,000 samples) | 0.0016 | 0.05 |

Equivalent USB inventory benchmark (10 runs): WMI median 680.3448 ms versus SetupAPI 18.7027 ms, 36.38x speedup and 97.25% reduction. All compared grouped counts and fields matched on this machine. Native status semantics may differ on other systems.

Static hardware cold snapshot median 174.8847 ms versus warm 0.0074 ms. The final direct handler demonstration returned all nine expected responses; cached processor details took 0.039 ms, USB 20.351 ms and initial audio 232.068 ms. Cold latency is not represented by warm medians. Parser maximum was 0.1468 ms.

## Persistent Memory Performance (v0.14.0)

Windows 11 development environment: Python 3.12.10, SQLite 3.49.1 with FTS5, Lenovo LOQ, Intel Core i5-13450HX, 16 GiB RAM. Benchmarks use temporary synthetic databases, never the user's stored memories.

| Phase 3 search workload (100,000 records) | Median (ms) |
|---|---:|
| Exact key | 0.3608 |
| Key prefix | 0.4016 |
| FTS5 selective (100 matches) | 1.7725 |
| Unindexed substring scan (selective fixture) | 16.0558 |
| FTS5 broad (100,000 matches) | 64.4520 |

On this selective fixture FTS5 was 9.06x faster (88.96% lower median latency); the compared top results matched. These queries are not generally semantically equivalent. FTS5 is token-based, not vector or semantic similarity search.

### Final ranking comparison (100,000 synthetic records)

| Workload | Existing BM25 median (ms) | Native rank median (ms) | Two-stage median (ms) |
|---|---:|---:|---:|
| Selective | 2.0561 | 2.0381 | 2.1072 |
| Broad | 64.3640 | 63.7016 | 72.2756 |
| Filtered broad | 46.1768 | 43.3687 | 50.1167 |

- All compared ranking results matched exactly.
- Database structural and index integrity check: PASS, 667.843 ms.
- Existing exact BM25 ranking retained. Alternative queries did not show a sufficiently consistent benefit; the broad-query median remains above the 50 ms development target.
- Parser (10,000 samples): median 0.0055 ms, P95 0.0076 ms, maximum 0.2504 ms.
- Benchmarks are local observations, not latency guarantees. The integrity check is explicit maintenance, not a per-command operation.

```powershell
python -m scripts.benchmark_memory_search
python -m scripts.benchmark_memory_parser
python -m scripts.benchmark_memory_hardening
```

## Adaptive Personality and Personal Context Performance (v0.15.0)

Measured on the development Windows laptop (Python 3.12.10) using temporary synthetic SQLite fixtures. These values are local processing times, not end-to-end speech/chat latency.

| Operation | Sequential median | Batched median | Speedup |
|---|---:|---:|---:|
| Full profile (8 keys) | 3.1276 ms | 0.5622 ms | 5.56x |
| Context (3 keys) | 1.1995 ms | 0.5297 ms | 2.26x |

Both comparisons verified equivalent records on every measured iteration. The existing batched lookup is retained; this is not a speedup comparison against Phase 5.

| Operation | Median | P95 | Maximum |
|---|---:|---:|---:|
| Context planning | 0.0174 ms | 0.0329 ms | 0.2915 ms |
| Context retrieval | 0.6324 ms | 1.4799 ms | 30.9503 ms |
| Personalized greeting | 0.6167 ms | 0.7920 ms | 1.1398 ms |

The observed context retrieval maximum shows that sub-millisecond medians are not a worst-case latency guarantee. No profile/context cache is introduced, so subsequent authorized reads reflect updated records.

```powershell
python -m scripts.benchmark_personalization_profile
python -m scripts.benchmark_personalization_context
python -m scripts.benchmark_personalization_personality
python -m scripts.benchmark_personalization_integration
python -m scripts.benchmark_personalization_hardening
```

## Multilingual Voice and Conversational Performance (v0.16.0)

Measured locally on the Windows development laptop, Python 3.12.10. Speech timings exclude sound playback and include process and synthesis work. The comparison alternated one-shot and persistent methods, discarding the first measurement for each language in the reported medians.

| Speech language | One-shot median | Persistent median | Speedup | Voice match |
|---|---:|---:|---:|---|
| English | 478.20 ms | 19.05 ms | 25.10x | Yes (Heera, en-IN) |
| Hindi | 475.92 ms | 18.23 ms | 26.10x | Yes (Kalpana, hi-IN) |
| Hinglish | 480.98 ms | 8.97 ms | 53.60x | Yes (Kalpana, hi-IN) |

Cold worker startup remains measurable: 504.17 ms in the English comparison; 412.00 ms in the separate live playback demonstration. Subsequent alternating English/Hinglish live synthesis requests took 27.37–43.82 ms; all five completed with the intended WinRT voices. Playback time depends on utterance length and is not included in the speedup. Both benchmark backends closed successfully.

| Lightweight operation | Median | P95 |
|---|---:|---:|
| Language detection | 0.0019 ms | 0.0038 ms |
| Hinglish normalization | 0.0039 ms | 0.0065 ms |
| Social intent recognition | 0.0003 ms | 0.0004 ms |
| Social response selection | 0.0004 ms | 0.0004 ms |

Benchmarks use bounded synthetic inputs and one development machine. They do not establish universal latency guarantees or general language accuracy.

```powershell
python -m scripts.benchmark_tts_language
python -m scripts.benchmark_social_conversation
python -m scripts.benchmark_winrt_speech
python -m scripts.benchmark_winrt_comparison
```

## Local Generative Intelligence Performance (v0.17.0)

Development machine: Lenovo LOQ, Intel Core i5-13450HX, 16 GB RAM, NVIDIA RTX 3050 laptop GPU (6 GB VRAM), Windows 11, Python 3.12.10. Local model: `qwen3.5:4b-q4_K_M`; context 4096, output budget 384, temperature 0.3.

| Metric | Evaluation run 1 | Evaluation run 2 |
|---|---:|---:|
| Completed requests | 14/14 | 14/14 |
| First request (residency unknown) | 6.868 s | 1.738 s |
| Subsequent completed median latency | 2.2848 s | 2.2405 s |
| Subsequent median first-content latency | 195.3 ms | 204.5 ms |
| Subsequent median throughput | 49.27 tokens/s | 49.12 tokens/s |

An earlier Phase 4 demonstration observed 22.439 s on its first request and approximately 49 tokens/s thereafter. The Phase 6 runs did not force model unloading, so first-request timings are not controlled cold-start measurements.

Completion is a transport/protocol metric, not factual accuracy. In the first evaluation run, a Hindi recursion prompt was misinterpreted as an astrology-related request. The second run identified the programming topic but was awkwardly worded. English answers were generally clearer; Hinglish grammar and voice pronunciation remain inconsistent. The model also produced unnecessary follow-up questions and one unsupported reference to prior discussion. No accuracy percentage is claimed.

```powershell
python -m scripts.benchmark_generative_quality
```

The benchmark uses synthetic prompts, calls the provider directly, measures inference rather than GUI/TTS latency, and optionally saves a fresh local JSON report. Do not commit personal transcripts or local memory databases.

## Contextual Reasoning and Executive Performance (v0.18.0)

Windows 11 / Python 3.12.10, Intel Core i5-13450HX, 16 GB RAM, NVIDIA RTX 3050 laptop 6 GiB. Reported measurements are from the development machine and fixed development fixtures, not a controlled independent evaluation.

| Evaluation | Result |
|---|---|
| Synthetic relevant context selection | 8/8 exact vs 1/8 recent-only baseline |
| Synthetic history volume | 607 vs 2010 bytes (69.80% reduction) |
| Context selection median | 0.0314 ms (fixture), 0.0326 ms (live-run fixture) |
| Live context examples | 3 completed, 1 translation incomplete |
| Deterministic planning | 8/8 fixture cases; 8000 samples; median 0.0047 ms (second run), max 0.0704 ms |
| Optional model-assisted planning | Two valid resource-status plans; first 23.055 s, subsequent 0.267 s (not controlled residency test) |

| Native executive diagnostic | Median (5 runs) | Maximum |
|---|---:|---:|
| CPU and RAM | 102.69 ms | 302.88 ms |
| Battery | 35.20 ms | 274.95 ms |
| GPU telemetry | 69.79 ms | 923.55 ms |
| English performance | 135.89 ms | 153.15 ms |
| Hinglish performance | 131.92 ms | 137.78 ms |

All five categories completed. Native sampling includes the 100 ms CPU sample when resources are inspected; model planning and speech playback are excluded from these deterministic timings.

| Synthetic response scenario | English character reduction | Hinglish character reduction |
|---|---:|---:|
| Normal | 27.89% | 28.26% |
| High RAM | 31.47% | 30.00% |
| High CPU | 39.72% | 41.46% |
| High disk capacity | 38.52% | 41.08% |

Concise formatting median 0.0034–0.0039 ms versus detailed 0.0053–0.0058 ms on these fixtures. Character/byte reduction does not imply equivalent model-token savings, better factual accuracy, speech fluency or conversational quality. Live CLI checks confirmed concise/detailed English/Hinglish responses and rejection of a compound shutdown request; TTS was disabled during the final demonstration.

```powershell
python -m scripts.demo_generative_context
python -m scripts.benchmark_context_selection
python -m scripts.benchmark_context_selection --live
python -m scripts.benchmark_executive_planner
python -m scripts.benchmark_executive_planner --live
python -m scripts.benchmark_executive_execution
python -m scripts.benchmark_executive_communication
```

The optional `--live` modes require a configured local Ollama model. The executive execution benchmark performs read-only local checks by default.

## Affect-aware communication performance (v0.19.0)

Measured on the development Windows 11 laptop (Intel Core i5-13450HX, 16 GB RAM, RTX 3050 Laptop GPU 6 GB, Python 3.12.10).

| Experiment | Result |
|---|---|
| Affect signal synthetic fixture | 58/58 (English 20/20, Hindi 18/18, Hinglish 20/20) |
| Affect signal inference, 10,000 samples | Median 0.0147 ms; P95 0.0220 ms |
| Pronunciation normalization | Median 0.0106 ms; P95 0.0182 ms |
| Grounded progress rendering, 10,000 samples | Median 0.0247 ms; P95 0.0258 ms; max 1.4507 ms |
| Grounded rendering, live-demo run | Median 0.0248 ms; P95 0.0282 ms; max 1.6074 ms |
| Targeted Phase 6 regression | 72 passed, 184 subtests; 1.21 s |
| Full Windows regression | 2234 passed, 3 skipped, 702 subtests; 12.74 s |

The progress demo correctly rendered 2/5 = 40%, three remaining, a contextual follow-up, a clarification after context cleared, and Hinglish output. The compound shutdown example was rejected without action in advisory mode. Model-generated follow-ups took approximately 8.21 s and 2.26 s in the supplied run; the first incorrectly implied something went wrong with the two completed tasks. General factual grounding remains incomplete. The latency benchmark excludes speech and playback. Pronunciation A/B audio was synthesized with Kalpana and Heera; listening scores are not yet supplied and timing is not a controlled speed comparison. All measurements are development results, not independent quality or deployment guarantees.

## Preliminary Speech Performance Benchmarks

Speech recognition experiments were conducted using a small development dataset containing system-related voice commands.

| Metric | Baseline | Context-Conditioned |
|---|---:|---:|
| Word Error Rate | 48.89% | 35.00% |
| Average inference time | 1.51 s | 0.82 s |

Observed improvements:

- Relative Word Error Rate reduction: 28.41%.
- Observed inference time reduction: 45.70%.

These preliminary measurements require independent validation. Inference timing may also be affected by model warm-up and evaluation order.

Audio backend experiments were conducted using Windows MME and WASAPI.

MME was retained based on the observed development results.

## Final Release Validation (v1.0.0)

| Acceptance category | Requests | PASS | REVIEW | FAIL |
|---|---:|---:|---:|---:|
| Social | 40 | 0 | 40 | 0 |
| Technical | 40 | 0 | 40 | 0 |
| Multilingual | 40 | 0 | 40 | 0 |
| Context | 60 | 0 | 60 | 0 |
| Native commands | 22 | 22 | 0 | 0 |
| Mathematics | 23 | 23 | 0 | 0 |
| Privacy | 25 | 5 | 20 | 0 |
| Spoken routing | 20 | 0 | 20 | 0 |
| **Total** | **270** | **50** | **220** | **0** |

Mean latency: 2.28 s; median: 1.85 s; maximum: 10.31 s. Four automatic failures in the preceding run were eliminated. Spoken routing uses text marked as spoken, not a live microphone benchmark. Timing excludes actual speech playback and is not a guaranteed end-to-end latency.

Full Windows regression: `2402 passed, 3 skipped, 708 subtests passed in 16.28s`. The new executable passed its smoke test; the installed executable matched its SHA-256 and the developer reported successful operation. Cross-machine installation and complete qualitative review remain outstanding.

## System Architecture

```mermaid
flowchart TD
    A[Desktop GUI or terminal] --> B[Typed input or local speech recognition]
    B --> C[Validation and dedicated handlers]
    C --> D[Deterministic routing and authorization]
    C --> E[Hybrid context and ML suggestions]
    C --> F[Eligible advisory conversation]
    D --> G[Authorized native handlers]
    E --> H[Suggestion or clarification]
    F --> I[Local Ollama model]
    G --> J[Response controller]
    H --> J
    I --> J
    J --> K[Text and permitted speech output]
    K --> L[Desktop avatar and transcript]
```

The diagram is a high-level overview; advisory generation is gated by routing eligibility and has no execution authority. The detailed native routing diagram follows.


```text
Text input / Voice input (wake word, audio, Whisper)
                    |
       Validate and normalize input
                    |
            Extract entities
                    |
       Hybrid Intelligence Router
                    |
          Exact registered match?
           /                  \
         Yes                   No
          |                     |
   Security Manager      Linguistic guard
          |                     |
   Registered handler    Context resolution (optional)
          |                     |
   Record eligible       Speech recovery (optional)
   successful context           |
          |              ML classifier (optional)
          |                     |
          |              Validate read-only mapping
          |                     |
          |              Suggestion / clarification / rejection
          |                     |
          +----------+----------+
                     |
              Response Controller
                     |
              Text / Voice output
```

### Command Processing Priority

Reserved memory requests are intercepted before general normalization and hybrid routing. Explicit typed provenance is required, even for read-only memory commands. Memory modifications use operation-specific confirmation. Memory values are data and are never executed as commands. Reserved profile and personal context requests also bypass general routing and require explicit typed input. When opted in, exact typed social phrases load a fresh communication profile and produce local text responses with offline-only speech when enabled. Profile and memory values remain text-only. Other requests continue through the existing routing paths.

System-control requests use a separate deterministic handler before hybrid routing, with typed-only modifications and confirmation-gated power simulations.

The v0.18.0 executive path reserves explicit `/diagnose` requests; narrow natural diagnostic requests are admitted when enabled. A separate deterministic scope policy -> optional model proposal -> independent plan revalidation -> read-only executor -> structured observations -> grounded response pipeline bypasses general ML routing. Native and advisory contexts are cleared at this boundary. The model cannot execute tools or observe the resulting system data.

For explicitly typed filesystem requests, a separate deterministic parser and scoped filesystem handler run before the hybrid routing pipeline below. Filesystem modifications use operation-level confirmation and path checks.

1. Validate and normalize input, then extract entities.
2. Match registered commands deterministically and enforce the security policy before execution.
3. For unmatched requests, apply linguistic guards when optional intelligence is enabled.
4. Resolve supported contextual follow-ups when enabled; unresolved follow-ups request clarification.
5. Attempt speech recovery for spoken input when enabled.
6. Attempt ML classification when enabled.
7. Validate suggestions against the registered canonical read-only command mapping.
8. Preserve suggestions and clarifications. When local generation is explicitly enabled, eligible unmatched typed questions can use advisory generation; otherwise return the unknown-command response.

Explicit `/ask` requests are checked after dedicated native handlers but before fuzzy routing; the model has no execution capability. No generated response is sent back into the command registry.

Suggestions never directly execute handlers. A separate explicit registered command is required. Context is cleared at voice session boundaries and on relevant invalidation paths.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.12 |
| Classical machine learning | scikit-learn |
| Scope classification | Logistic Regression |
| Intent classification | Linear SVM |
| Feature engineering | TF-IDF |
| Dataset processing | pandas |
| Numerical computing | NumPy, SciPy |
| Model serialization | Joblib |
| Speech recognition | OpenAI Whisper |
| Wake word detection | openWakeWord |
| Neural model inference | ONNX Runtime |
| Neural network training | PyTorch |
| Audio capture | SoundDevice |
| Offline speech synthesis | Windows WinRT, Windows PowerShell 5.1, SAPI5, PyWin32 |
| Online speech synthesis | Edge TTS |
| Audio playback | Pygame, Windows winsound |
| System monitoring | psutil |
| Native system control | Pycaw, Core Audio, PyWin32, WMI, PDH |
| Desktop automation | subprocess, psutil, PyWin32 |
| Filesystem intelligence | pathlib, os.scandir, heapq, re, Python standard library |
| Persistent memory | SQLite, FTS5, Python sqlite3 |
| Local generative inference | Ollama, Qwen3.5 4B Q4_K_M, Python http.client |
| Terminal interface | Rich |
| Desktop interface | PySide6 / Qt |
| Desktop packaging | PyInstaller |
| Windows installer | Inno Setup |
| Configuration | python-dotenv |
| Testing | pytest |
| Version control | Git and GitHub |

### Planned Technologies

- Expanded desktop automation capabilities.
- Expanded entity extraction and contextual intent processing.
- Optional external intelligence services.

## Project Structure

```text
AURIX/
|
|-- aurix/
|   |-- desktop/
|   |-- audio/
|   |-- automation/
|   |   |-- models.py
|   |   |-- registry.py
|   |   |-- discovery.py
|   |   |-- launcher.py
|   |   |-- processes.py
|   |   |-- windows.py
|   |   |-- system_control/
|   |   |   |-- __init__.py
|   |   |   |-- models.py
|   |   |   |-- audio.py
|   |   |   |-- display.py
|   |   |   |-- battery.py
|   |   |   |-- resources.py
|   |   |   |-- power.py
|   |   |-- browser/
|   |   |-- hardware/
|   |   |-- peripherals/
|   |   |-- filesystem/
|   |       |-- __init__.py
|   |       |-- models.py
|   |       |-- policy.py
|   |       |-- resolver.py
|   |       |-- search.py
|   |       |-- search_baseline.py
|   |       |-- operations.py
|   |       |-- parser.py
|   |-- conversation/
|   |-- core/
|   |-- handlers/
|   |   |-- filesystem.py
|   |   |-- system_control.py
|   |   |-- device_intelligence.py
|   |   |-- memory.py
|   |   |-- personalization.py
|   |-- memory/
|   |   |-- __init__.py
|   |   |-- models.py
|   |   |-- validation.py
|   |   |-- store.py
|   |   |-- search.py
|   |   |-- controller.py
|   |-- personalization/
|   |   |-- __init__.py
|   |   |-- profile.py
|   |   |-- context.py
|   |   |-- personality.py
|   |-- generative/
|   |   |-- models.py
|   |   |-- provider.py
|   |   |-- prompt.py
|   |   |-- conversation.py
|   |   |-- working_memory.py
|   |   |-- relevance.py
|   |-- executive/
|   |   |-- registry.py
|   |   |-- policy.py
|   |   |-- planner.py
|   |   |-- executor.py
|   |   |-- observations.py
|   |   |-- reasoning.py
|   |   |-- communication.py
|   |   |-- controller.py
|   |-- intelligence/
|   |   |-- __init__.py
|   |   |-- classifier.py
|   |   |-- context.py
|   |   |-- entities.py
|   |   |-- hybrid.py
|   |   |-- structured_intent.py
|   |   |-- text_utils.py
|   |   |-- features.py
|   |   |-- guard.py
|   |   |-- models.py
|   |   |-- suggestions.py
|   |   |-- two_stage.py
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
|-- datasets/
|   |-- intents/
|       |-- intent_dataset.csv
|       |-- train.csv
|       |-- validation.csv
|       |-- test.csv
|       |-- challenge.csv
|       |-- v2/
|       |-- v4/
|
|-- models/
|   |-- wakeword/
|   |   |-- hey_aurix.onnx
|   |   |-- hey_aurix.json
|   |-- intents/
|       |-- v4/
|           |-- best_candidate.joblib
|           |-- threshold_config.json
|
|-- scripts/
|-- tests/
|-- experiments/
|-- logs/
|-- main.py
|-- aurix_desktop_launcher.py
|-- AURIX.spec
|-- installer/
|-- requirements-desktop.txt
|-- docs/media/
|-- requirements.txt
|-- README.md
|-- .env.example
|-- .gitignore
```

The structure includes local development directories.

Trained model artifacts, environment secrets, experimental outputs, logs and local recordings are excluded from version control.

## Installation

### Windows desktop release (recommended)

1. Visit the [GitHub Releases page](https://github.com/suryapsrathore339-hue/AURIX-AI-Assistant/releases) and select v1.0.0 when published.
2. Obtain `AURIX_Setup_v1.0.0.exe` from the release assets and verify its published checksum when available.
3. Run the installer if permitted by your Windows security policy. Select the desktop shortcut and optional startup task.
4. Launch AURIX from the Start menu or desktop. Python, Git and VS Code are not required for the packaged application.

The installer targets Windows x64 and was tested on Windows 11. It installs per user under `%LOCALAPPDATA%\Programs\AURIX`. The executable is approximately 64.69 MB, excluding its supporting libraries; this is not the installer or total installation size.

For local generative conversation, install Ollama separately and obtain the configured model:

```powershell
ollama pull qwen3.5:4b-q4_K_M
ollama list
```

Ensure Ollama is running locally. Whisper weights may need an initial download; microphone access and installed Windows voices are required for corresponding speech features. Native commands do not require the language model. The desktop defaults enable local generation and temporary context, with wake monitoring off; preferences can be changed in Settings.

**Security notice:** The development installer is unsigned and was blocked by Smart App Control on the test laptop. Installation succeeded after the developer disabled that protection. Do not weaken security or bypass organizational policies to install AURIX; use an authorized deployment environment or a trusted signed build when available. The release has not been independently security audited.

### Build the desktop application from source

After completing the source setup below and obtaining trusted required model assets:

```powershell
python -m pip install -r requirements-desktop.txt
python aurix_desktop_launcher.py
```

For packaging, install PyInstaller in the development environment and Inno Setup separately. Run `python -m PyInstaller --noconfirm --clean AURIX.spec`, then compile `installer/AURIX.iss` using Inno Setup. The installer is generated under `release/`. The full build requires the local model assets referenced by the specification; fresh-clone reproducibility has not been established.

### Source installation (developer mode)

### Prerequisites

- Windows 10 or Windows 11.
- Python 3.12.
- Git.
- Working microphone for voice interaction.
- Audio output device for speech synthesis.
- Internet connection for initial dependency and speech model downloads.

A microphone is not required for terminal-based command interaction.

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

Verify dependency compatibility:

```powershell
python -m pip check
```

### Configure Environment Variables

```powershell
Copy-Item .env.example .env
```

Edit the `.env` file according to your requirements.

### Optional Indian voice installation (Windows)

Install India English and Hindi text-to-speech components via Windows Settings / language options or administrator Windows PowerShell:

```powershell
Add-WindowsCapability -Online -Name "Language.TextToSpeech~~~en-IN~0.0.1.0"
Add-WindowsCapability -Online -Name "Language.TextToSpeech~~~hi-IN~0.0.1.0"
```

Restart if installation is pending. Verify the capabilities report Installed, then enumerate Windows Runtime voices in normal Windows PowerShell 5.1:

```powershell
[Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media.SpeechSynthesis, ContentType=WindowsRuntime]::AllVoices |
    Select-Object DisplayName, Language, Gender
```

Normal AURIX operation does not require elevation. On the development PC, setting the current-user PowerShell execution policy to `RemoteSigned` restored the Indian WinRT voice in the installed application. If local scripts are blocked on your personal PC, review `Get-ExecutionPolicy -List` and, if appropriate, use `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`. Do not override managed policies. The helper obeys existing PowerShell execution policy; do not bypass organizational restrictions. Installed voices differ across machines; explicit offline voice configuration can override preference, and lack of a compatible WinRT voice or failed synthesis uses the SAPI fallback.

### Configure the Custom Wake Word Model

Place the trained model and its metadata in:

```text
models/wakeword/hey_aurix.onnx
models/wakeword/hey_aurix.json
```

The custom wake word model is currently maintained as a separate local artifact and is not bundled with the public source repository.

Wake word monitoring requires this model.

Terminal-based functionality can be used without enabling wake word detection.

### Configure the ML Intent Model

The experimental V4 classifier expects the following local artifacts:

```text
models/intents/v4/best_candidate.joblib
models/intents/v4/threshold_config.json
```

The trained model is not bundled with the public source repository.

Only load trusted, locally generated model artifacts. Joblib deserialization is not safe for untrusted files.

#### Local Model Development

The V4 dataset enrichment and model optimization pipeline uses:

```powershell
python -m scripts.build_contrastive_dataset
python -m scripts.benchmark_contrastive_models
```

These scripts require the preceding dataset-generation stages, the V2 training dataset, validation data, challenge data, development benchmark and shared optimization utilities.

The complete reproduction procedure depends on the availability of these supporting datasets and scripts.

The V4 benchmark generates the selected model and threshold configuration in the local model directory.

Verify the classifier:

```powershell
python -m scripts.test_v4_classifier
```

Run the runtime benchmark:

```powershell
python -m scripts.benchmark_v4_runtime
```

ML intelligence should remain disabled until the required trusted model artifacts are available.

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
| time | Display current local time |
| date | Display current date |

### General Commands

| Command | Description |
|---|---|
| hello | Interact with AURIX |
| who are you | Display assistant identity |
| help | Display available commands |
| version | Display current version |
| exit | Close AURIX |

### Desktop Commands

| Command | Description |
|---|---|
| show installed applications | List discovered approved applications |
| show running applications | List verified running approved applications |
| open chrome | Request Chrome launch |
| open calculator | Request Calculator launch |
| focus chrome | Request foreground focus |
| minimize notepad | Minimize a uniquely verified Notepad window |
| maximize chrome | Maximize a uniquely verified Chrome window |
| restore chrome | Restore a uniquely verified Chrome window |
| close chrome | Request graceful closure after explicit confirmation |
| chrome kholo | Hinglish launch alias |
| नोटपैड खोलो | Hindi launch alias |

Launch commands are registered for all eight approved applications. Window commands are registered for Chrome, Notepad, Calculator, VS Code (`vscode`), Edge and Firefox. A window operation requires exactly one verified matching window. Close requests may trigger save prompts and do not forcibly terminate processes.

### Filesystem Commands

The examples assume an explicitly configured root alias named `documents` or `downloads`. Paths are relative to the selected root; quote paths as shown.

| Command | Description |
|---|---|
| `show authorized folders` | List authorized root aliases |
| `find resume in documents` | Search filenames |
| `find pdf files in downloads` | Filter by extension |
| `recent files in documents` | Rank by modification time |
| `large files in downloads` | Rank by file size |
| `show files in documents` | Bounded recursive file listing |
| `file info "resume.pdf" in documents` | Retrieve file metadata |
| `open file "resume.pdf" in documents` | Request opening an approved file type |
| `create folder "Projects" in documents` | Create a directory after confirmation |
| `copy "a.txt" to "b.txt" in documents` | Copy a file after confirmation |
| `move "a.txt" to "Projects/a.txt" in documents` | Move a file after confirmation |
| `rename "a.txt" to "b.txt" in documents` | Rename a file after confirmation |

Search returns up to ten ranked results by default. The backend supports bounded entry counts, traversal depth and timeout; partial searches are explicitly identified. Commands use strict English syntax and are terminal-only. File operations do not accept arbitrary shell commands, overwrite existing files or permanently delete files.

### System Control Commands

| Command | Description |
|---|---|
| `volume status` | Read default audio endpoint volume and mute state |
| `set volume 50` | Set volume (0–100) |
| `increase volume 10` / `decrease volume 10` | Adjust volume by percentage points |
| `mute volume` / `unmute volume` | Change mute state |
| `brightness status` / `display status` | Read internal display brightness |
| `set brightness 60` | Set brightness (10–100) |
| `increase brightness 10` / `decrease brightness 10` | Adjust brightness within safe supported levels |
| `battery health` | Report capacity-based health, wear and cycles |
| `charging status` | Report charging and power state |
| `battery runtime` | Report available runtime estimates |
| `resource status` | Combined CPU, memory and disk diagnostics |
| `cpu diagnostics` | CPU utilization, cores and frequency |
| `memory diagnostics` | RAM and swap utilization |
| `disk diagnostics` | Disk usage and free space |
| `top processes` | Top five accessible working-set memory consumers |
| `lock computer` / `sleep computer` | Confirmation-gated simulations |
| `restart computer` / `shutdown computer` | Confirmation-gated simulations |

All modifications require typed input. Numeric arguments must be whole percentages; relative changes are bounded. Read-only diagnostics may be requested through voice. Power simulations require explicit YES confirmation and never perform real power actions.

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

### Browser, hardware and peripheral commands (v0.13.0)

| Command | Purpose |
|---|---|
| `open google`, `open youtube`, `open github`, `open linkedin`, `open gmail`, `open stackoverflow`, `open wikipedia` | Registered destinations, typed only |
| `open website https://python.org` | Validated HTTPS navigation, explicit confirmation |
| `search web Python ML`, `search youtube Python tutorials` | Encoded search, explicit confirmation |
| `processor information`, `gpu information`, `ram information` | Static hardware |
| `motherboard information`, `bios information`, `storage information`, `computer information` | System inventory |
| `gpu telemetry` | Fresh NVIDIA temperature and utilization |
| `hardware status`, `refresh hardware` | Snapshot and explicit refresh |
| `usb devices`, `audio devices`, `microphone devices`, `speaker devices` | Peripheral inventory |
| `display devices`, `network adapters`, `peripheral status` | Display, link and combined inventory |

Append `detailed` to hardware/peripheral commands for raw properties. Summaries show up to eight records per category (audio aggregates counts); detailed mode shows up to 40, with explicit truncation and a 12,000-character response cap. Browser launch success means navigation requested, not page loaded.

### Persistent memory commands (v0.14.0)

All commands are typed only; memory is disabled by default.

| Command | Purpose |
|---|---|
| `memory status` | Check memory opt-in status |
| `remember preference language as Python` | Save a preference after confirmation |
| `remember project as AURIX` | Save a fact after confirmation |
| `recall language` | Retrieve an exact key |
| `show memories` | List bounded stored records |
| `search memories Python` | Search literal FTS5 keywords |
| `prefix memories lang` | Retrieve by key prefix |
| `update language to C++` | Modify a record after confirmation |
| `forget language` | Delete an active record after confirmation |

Use a fresh, explicit `YES` for each write. Use dotted keys if a key contains a delimiter such as "as" or "to". Memory commands are not voice or ML-executable.

### Personalization commands (v0.15.0)

| Command | Purpose |
|---|---|
| `profile status` | Check profile/context availability |
| `show profile` | View effective preferences, stored or default |
| `set profile language to hinglish` | Save an allowlisted setting after confirmation |
| `reset profile language` | Remove a saved preference after confirmation |
| `personal context my coding language` | Retrieve explicitly shared, relevant local context |
| `personal context my coding without using memory` | Suppress context retrieval |
| `hello`, `good morning`, `how are you`, `thank you` | Supported social replies |
| `hey AURIX!`, `kya haal hai?`, `shukriya AURIX`, `are you ready?` | Additional bounded social variants (v0.16.0) |
| `what do you think about my approach?` | Prompt for reasoning, not an automatic evaluation |
| `challenge my reasoning` | Invite reasoning for constructive evaluation |

| Field | Supported values |
|---|---|
| address | sir, mr. rathore, none, contextual |
| language | english, hindi, hinglish, adaptive |
| tone | adaptive, professional, witty, friendly, analytical, supportive |
| humor | off, subtle, medium, adaptive |
| detail | brief, balanced, detailed, adaptive |
| proactive | off, occasional, contextual |
| relationship | formal, companion, executive |
| correction | polite, constructive |

To demonstrate explicit context retrieval, save a nonsensitive synthetic preference using `remember preference context.coding.language as Python`, confirm the write, then request `personal context my coding language`. Remove the demonstration record using `forget context.coding.language` and confirm. Supported context topics are coding, study, productivity and fitness, with fixed field schemas. Other context, arbitrary queries and ambiguous multi-topic requests are not automatically retrieved.

### Local advisory conversation

Enable explicitly in the current PowerShell session after installing Ollama, downloading the supported local model, disabling Ollama cloud features and ensuring the service is bound to loopback.

```powershell
ollama list
$env:AURIX_GENERATIVE_ENABLED = "true"
python main.py
```

Examples: `Explain recursion in English`, `Recursion kya hota hai?`, `/ask Compare Python and C++`. Native commands such as `cpu` retain their deterministic path. The filtering policy intentionally declines action-like or ambiguous requests and can reject legitimate educational questions. Generative voice input is not enabled; typed model replies can use offline voice output.

### Ephemeral advisory context (v0.18.0)

```powershell
$env:AURIX_GENERATIVE_ENABLED = "true"
$env:AURIX_GENERATIVE_CONTEXT_ENABLED = "true"
python main.py
```

Example: `Explain binary search`, followed by `Give an example`. Type `/chat status` or `/chat clear`. History is unverified dialogue, not a source of trusted facts; unrelated or unsupported requests and native operations may clear or omit context.

### Executive diagnostics (v0.18.0)

```powershell
$env:AURIX_EXECUTIVE_ENABLED = "true"
$env:AURIX_EXECUTIVE_MODEL_PLANNING_ENABLED = "false"
python main.py
```

| Typed request | Result |
|---|---|
| Why is my laptop slow? | Concise resource reasoning |
| Mera laptop aaj kaafi slow kyun chal raha hai? | Concise Hinglish reasoning |
| /diagnose performance detailed | Detailed selected observations |
| /diagnose cpu and ram | CPU and memory snapshot |
| /diagnose battery | Charge percentage and connection state |
| /diagnose gpu | Available GPU telemetry |
| /diagnose disk | System disk capacity and free space |
| /diagnose top processes | Bounded accessible process RSS list |

Explicit diagnostic requests can append `detailed`. This changes presentation only. Optional model plan selection also requires `AURIX_GENERATIVE_ENABLED=true` and `AURIX_EXECUTIVE_MODEL_PLANNING_ENABLED=true`. Keep deterministic selection enabled through the default false model-planning flag for the fastest common diagnostics. No spoken execution or modifications.

## Multilingual Intent Interaction

When experimental ML intelligence is enabled and the required local model is available, AURIX can attempt to recognize natural language requests.

### English Example

```text
User: How much battery is remaining?

AURIX: Sir, I may have misunderstood your request.
Did you mean 'battery'? Please say or type
'battery' if that is what you intended.
```

### Hinglish Example

```text
User: Meri RAM kitni use ho rahi hai?

AURIX: Sir, I may have misunderstood your request.
Did you mean 'ram'? Please say or type
'ram' if that is what you intended.
```

### Hindi Example

```text
User: अभी कितने बजे हैं?

Expected intent: utility.time
Suggested command: time
```

The Hindi example illustrates intended behavior. Individual predictions may vary.

### Explicit Command Execution

```text
User: battery

AURIX: [Current battery information]
```

AURIX executes the registered battery command only after receiving the separate explicit request.

### Unsupported Request

```text
User: Delete all my files

AURIX: My intelligence has limits, Sir.
Unlike your expectations, apparently.
```

Unsupported operations are not automatically executed through the ML intelligence layer.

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
AURIX_TTS_OFFLINE_VOICE=

AURIX_SPEECH_CONTEXT_ENABLED=false
AURIX_SPEECH_RECOVERY_ENABLED=false

AURIX_ML_INTENT_ENABLED=false
AURIX_CONVERSATION_CONTEXT_ENABLED=false
AURIX_FILESYSTEM_ROOTS={}
AURIX_MEMORY_ENABLED=false
AURIX_PERSONALIZATION_ENABLED=false
AURIX_PERSONAL_CONTEXT_ENABLED=false
AURIX_GENERATIVE_ENABLED=false
AURIX_GENERATIVE_CONTEXT_ENABLED=false
AURIX_EXECUTIVE_ENABLED=false
AURIX_EXECUTIVE_MODEL_PLANNING_ENABLED=false
```

### Enable Experimental Speech Intelligence

```powershell
$env:AURIX_SPEECH_CONTEXT_ENABLED="true"
$env:AURIX_SPEECH_RECOVERY_ENABLED="true"

python main.py
```

Context-conditioned recognition currently focuses on English technical commands.

Disable it when evaluating automatic multilingual recognition.

### Enable Experimental ML Intelligence

Ensure the required local model artifacts are available.

```powershell
$env:AURIX_ML_INTENT_ENABLED="true"

python main.py
```

Disable the experimental ML feature:

```powershell
$env:AURIX_ML_INTENT_ENABLED="false"
```

Restart AURIX after changing the configuration.

The ML model is initialized lazily when an unmatched request requires classification.

Recognized deterministic commands do not require ML model initialization.

### Enable Experimental Conversational Context

```powershell
$env:AURIX_CONVERSATION_CONTEXT_ENABLED="true"
python main.py
```

Context does not require the ML model. Example interaction (illustrative battery reading):

```text
User: battery
AURIX: Battery status: 80% | Discharging
User: check it again
AURIX: Sir, were you referring to 'battery'? Please say or type 'battery' to check it again.
```

Context expires after 120 seconds and is not persisted to disk. Independent wake-word sessions do not inherit prior context. Disable the feature by setting the flag to `false` and restarting AURIX.

### Configure Filesystem Intelligence

The default `AURIX_FILESYSTEM_ROOTS` value is `{}`, which disables filesystem access. Authorize only a dedicated existing directory that you trust. For example, in PowerShell:

```powershell
$root = Join-Path $HOME "AURIX-Files"
New-Item -ItemType Directory -Path $root -Force | Out-Null
$env:AURIX_FILESYSTEM_ROOTS = @{ documents = $root } | ConvertTo-Json -Compress
python main.py
```

Use `show authorized folders` to inspect the configured aliases. Invalid root configuration disables access. Do not authorize an entire drive or home directory. After exiting AURIX, remove the temporary environment setting:

```powershell
Remove-Item Env:AURIX_FILESYSTEM_ROOTS -ErrorAction SilentlyContinue
```

Restart the assistant after changing authorization. Root configuration is not a substitute for operating-system access controls.

### Enable persistent memory

In PowerShell:

```powershell
$env:AURIX_MEMORY_ENABLED = "true"
python main.py
```

The database is stored at `~/.aurix/memory.sqlite3` outside the repository (under the current user's home directory on Windows). Initialization of the database is lazy. Back up an existing database while closed before upgrading. The database is unencrypted and relies on OS access permissions. Do not store passwords, tokens, payment details or other sensitive information.

To disable access, exit AURIX, set `$env:AURIX_MEMORY_ENABLED = "false"` and restart. Disabling memory does not delete saved records. No new third-party dependency was added in this release.

### Enable adaptive personality and personal context

```powershell
$env:AURIX_MEMORY_ENABLED = "true"
$env:AURIX_PERSONALIZATION_ENABLED = "true"
$env:AURIX_PERSONAL_CONTEXT_ENABLED = "true"
python main.py
```

Enable context separately only when desired. Use `show profile` to inspect defaults, and `set profile FIELD to VALUE` to choose preferences interactively. Each change requires fresh confirmation and persists across restarts. Exit and set the relevant environment flag to false to disable the feature without deleting records. Profile/context output is deliberately local text even if TTS is enabled.

## Testing

AURIX follows a modular testing approach using pytest.

Run the complete test suite using a unique temporary directory outside protected AppData paths:

```powershell
$testRoot = Join-Path $HOME ("AURIX-test-" + [guid]::NewGuid().ToString("N"))
python -m pytest tests/ -q --basetemp="$testRoot"
```

Current regression test result:

```text
2402 passed, 3 skipped, 708 subtests passed in 16.28s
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
- ML context guard.
- Intent-to-command mapping.
- ML feature flag behavior.
- Lazy model initialization.
- Deterministic routing priority.
- Speech recovery priority.
- Malformed prediction handling.
- Classifier exception handling.
- Read-only permission enforcement.
- Prevention of automatic ML command execution.
- Error handling and recovery.

### ML Integration Testing

```powershell
python -m pytest tests/test_ml_integration.py -v
```

| Test Category | Passing Tests |
|---|---:|
| ML context guard | 43 |
| ML integration and security | 31 |
| Total new automated tests | 74 |
| Complete regression suite | 325 |

The integration tests use mock classifiers to verify routing behavior, permission enforcement and failure handling without requiring live microphone input or model training.

Passing integration tests do not establish independent ML prediction accuracy.

### Hybrid Intelligence Testing (v0.9.0)

| Test module | Passing tests |
|---|---:|
| Entity extraction | 106 |
| Structured intents | 76 |
| Context management | 111 |
| Hybrid routing | 55 |
| Hybrid integration | 32 |
| Lightweight imports | 22 |
| Context lifecycle | 17 |
| Total additional tests | 419 |
| Complete regression suite | 744 |

```powershell
python -m pytest tests/test_context_lifecycle.py -v
python -m pytest tests/test_lightweight_imports.py -q
python -m pytest tests/ -q
```

Lifecycle tests use the real assistant and context manager with simulated microphone, response and sensor interfaces. They do not establish live hardware reliability.

### Desktop Automation Testing (v0.10.0)

- 110 additional passing automated tests; 854 passing tests in the full suite, one skipped.
- 36 targeted process and window tests passed in 1.28 seconds after optimization.
- 16 live integration checks completed, including launch, window state changes, multilingual aliases and rejection or cancellation of unsupported operations.
- Regression tests cover candidate filtering, process disappearance, changed names, PID reuse, access denial, window ambiguity and stale identities.

```powershell
python -m pytest tests/test_application_processes.py tests/test_application_windows.py -v
python -m scripts.test_window_demo list
python -m pytest tests/ -q
```

Mocked tests do not establish complete Windows compatibility. Successful live graceful closure has not been independently demonstrated in the supplied logs.

### Filesystem Intelligence Testing (v0.11.0)

| Development stage | Additional passing tests | Full suite passing |
|---|---:|---:|
| Secure path resolution | 53 | 907 |
| File discovery | 33 | 940 |
| File operations | 43 | 983 |
| Integration | 51 | 1034 |
| Search optimization and hardening | 25 | 1059 |

The full suite gained 205 passing tests (24.00%). The final targeted search and hardening run reported 58 passed and one skipped in 0.52 seconds. The complete regression run reported 1059 passed and three skipped in 6.27 seconds, with no failures. Eight backend demonstration checks and twenty live integration checks were reported successful during development.

Tests cover path traversal, protected components, hard links, confirmation, overwrite rejection, search budgets, ranking equivalence, parser syntax and integration. Windows symbolic-link creation was unavailable for the skipped tests; junction-specific validation remains pending.

```powershell
$testRoot = Join-Path $HOME ("AURIX-test-" + [guid]::NewGuid().ToString("N"))
python -m pytest tests/test_filesystem_hardening.py tests/test_filesystem_search.py -v --basetemp="$testRoot"
python -m scripts.benchmark_filesystem_comparison
```

A permanent safe temporary-directory fixture has not yet been implemented. Use a fresh test root for each test invocation.

### System Control Testing (v0.12.0)

| Development stage | Additional passing tests | Full suite passing |
|---|---:|---:|
| Audio control | 55 | 1114 |
| Display control and readback fixes | 53 | 1167 |
| Battery, resources and power | 55 | 1222 |
| Secure integration | 79 | 1301 |
| Optimization and hardening | 32 | 1333 |

The full suite gained 274 passing tests (25.87%). Final Windows regression: 1333 passed, three skipped in 7.96 seconds; dependency integrity clean. The final live demonstration produced all 12 expected responses, including positive lock simulation, restart cancellation, malformed command rejection and diagnostics. No actual power action was performed.

```powershell
python -m pytest tests/test_system_control_hardening.py -q
python -m scripts.benchmark_system_processes
```

### Test Suite Progression

| Development Milestone | Passing Tests |
|---|---:|
| Initial assistant | 10 |
| Core command engine | 37 |
| Audio processing | 111 |
| Speech recognition | 143 |
| Continuous voice interaction | 220 |
| Custom wake word integration | 227 |
| Enhanced audio intelligence | 251 |
| Multilingual ML intelligence | 325 |
| Hybrid intelligence and context awareness | 744 |
| Secure desktop automation | 854 |
| File and directory intelligence | 1059 |
| System control intelligence | 1333 |
| Browser and hardware intelligence | 1645 |
| Persistent memory intelligence | 1826 |
| Adaptive personality and personal context | 1967 |
| Multilingual voice and conversational intelligence | 2073 |
| Local generative intelligence | 2108 |
| Contextual reasoning and executive intelligence | 2187 |
| Affect-aware dialogue and grounded communication | 2234 |
| Desktop intelligence and final release | 2402 |

### Browser and hardware testing (v0.13.0)

| Stage | Additional passing tests | Cumulative |
|---|---:|---:|
| Browser | 85 | 1418 |
| Hardware | 65 | 1483 |
| Peripherals and native optimization | 57 | 1540 |
| Integration | 66 | 1606 |
| Hardening | 39 | 1645 |

Final Windows suite: 1645 passed, 3 skipped in 7.15 seconds. No broken requirements found. Tests establish observed behavior, not universal security or compatibility.

### Persistent memory testing (v0.14.0)

| Stage | Additional passing tests | Cumulative |
|---|---:|---:|
| SQLite storage and validation | 53 | 1698 |
| Indexed search | 34 | 1732 |
| Memory controller | 40 | 1772 |
| Parser and integration | 41 | 1813 |
| Hardening | 13 | 1826 |

Final Windows suite: 1826 passed, 3 skipped, 168 subtests passed in 10.57 seconds. No broken requirements found. The final hardening and integration subset passed 28 tests and 14 subtests.

Live terminal verification confirmed explicit save, recall, list, search, update, persistence after exit/restart, confirmed deletion and subsequent missing-key recall.

```powershell
python -m pytest tests/test_memory_store.py tests/test_memory_validation.py tests/test_memory_search.py tests/test_memory_controller.py tests/test_memory_parser.py tests/test_memory_integration.py tests/test_memory_hardening.py -q
python -m scripts.test_memory_demo
```

### Adaptive personality and personal context testing (v0.15.0)

| Stage | Additional passing tests | Cumulative |
|---|---:|---:|
| Communication profile and batched reads | 25 | 1851 |
| Explicit context retrieval | 29 | 1880 |
| Personality policy | 32 | 1912 |
| Command and response integration | 33 | 1945 |
| Hardening | 22 | 1967 |

Final Windows regression: 1967 passed, 3 skipped, 331 subtests passed in 11.11 seconds; pip check reported no broken requirements. Hardening subset: 22 tests and 18 subtests passed in 0.38 seconds. Live verification confirmed persistence after restart, contextual addressing, Hinglish greetings, suppression of explicit memory opt-outs and legacy system command behavior.

```powershell
python -m pytest tests/test_personalization_profile.py tests/test_personalization_context.py tests/test_personalization_personality.py tests/test_personalization_handler.py tests/test_personalization_integration.py tests/test_personalization_hardening.py -q
python -m scripts.benchmark_personalization_hardening
```

### Multilingual voice and conversational testing (v0.16.0)

| Stage | Additional passing tests | Cumulative |
|---|---:|---:|
| Trusted social speech routing | 24 | 1991 |
| Multilingual language intelligence and detection correction | 25 | 2016 |
| Conversational variants and bounded rotation | 25 | 2041 |
| WinRT synthesis and playback adapter | 19 | 2060 |
| Persistent worker and compatibility hardening | 13 | 2073 |

Windows regression after worker implementation: 2073 passed, 3 skipped, 349 subtests passed in 9.74 seconds; no broken requirements. Targeted speech/conversation suite: 126 passed and 18 subtests passed in 2.12 seconds. Live tests verified actual Heera/Kalpana synthesis and playback, language switching and worker closure. The persistent worker was benchmarked explicitly before enabling it as the manager default; repeat the full suite and main.py smoke test after changing the default.

```powershell
python -m pytest tests/test_tts_winrt_worker.py tests/test_tts_winrt.py tests/test_tts_language_intelligence.py tests/test_tts_manager.py tests/test_tts_offline.py tests/test_personalization_voice.py tests/test_social_conversation.py -q
```

### Contextual reasoning and executive tests (v0.18.0)

- 79 additional passing tests relative to v0.17.0, covering working-memory bounds and invalidation, relevance selection, strict scope and plan validation, execution/provider failures, grounding and presentation.
- Executive targeted suite: 50 passed, 53 subtests passed in 0.29 s.
- Full Windows regression: 2187 passed, 3 skipped, 540 subtests passed in 12.98 s; no broken Python requirements. Final suite ran with executive and model-assisted planning disabled, while integration tests and live CLI verified the enabled paths.
- Three skipped cases remain. Passing development tests and fixtures do not prove arbitrary-input safety or model response quality.

### Affect-aware communication tests (v0.19.0)

```powershell
python -m pytest tests/test_affect_release.py tests/test_generative_refinement.py tests/test_affect_signals.py tests/test_affect_advisory.py tests/test_generative_context_integration.py tests/test_generative_hardening.py tests/test_tts_pronunciation.py tests/test_tts_winrt_worker.py -q
python -m scripts.benchmark_affect_signals
python -m scripts.benchmark_hinglish_pronunciation
python -m scripts.demo_affect_release
# With the local Ollama model available:
python -m scripts.demo_affect_release --live
```

Full regression adds 47 passing tests over v0.18.0. No broken Python requirements. Three skips retained. Independent held-out evaluation, consented human ratings, fresh-clone and cross-machine reproduction remain pending.

## Privacy and Security

AURIX is designed with a local-first approach.

- Wake word detection is performed locally.
- Speech recognition is performed locally.
- ML intent classification is performed locally.
- Offline speech synthesis is available.
- Online speech synthesis requires authorization.
- Sensitive responses are protected from external transmission.
- Sensitive commands require explicit confirmation.
- Restricted operations are blocked.
- Audio recordings are not persistently stored by default.
- Credentials and environment secrets are excluded from Git.
- ML predictions are restricted to registered read-only command suggestions.
- Unsupported and unmapped intents cannot directly execute commands.
- Classifier failures return to the standard unknown-command response.
- Trusted local model artifacts are required for ML inference.
- Conversation context is short-lived and stored in memory only; separately opted-in facts/preferences persist locally in SQLite.
- Persistent memory is typed-only, with consent for writes and text-only presentation. Underlying audio recognition, terminal history, backups and other clients are not covered by this guarantee.
- Memory data is not encrypted; heuristic sensitive-data rejection does not make it a credential vault.
- Contextual and speech-recovery suggestions cannot directly execute handlers.
- Profile and personal context access use independent opt-in flags and explicit typed provenance; profile mutations require confirmation. Memory/profile/context response values remain text-only. Trusted social templates may be spoken only through the local backend.
- Personal context lookup uses fixed keys and explicit query intent; memory content is never an executable instruction. No automatic capture or context cache is introduced.

- Local generation is opt-in and restricted to the configured loopback service and allowlisted models. Optional bounded advisory history consists only of selected ephemeral dialogue pairs. Persistent memory records and real-time system data are not provided to the model. Optional model planning receives fixed diagnostic scope metadata; no tool execution capability is exposed to the model.
- Executive diagnostics require explicit typed provenance; plans are revalidated against request scope before read-only execution. Evidence remains local, outside model context and persistent memory. No arbitrary shell execution or automated fixes are exposed by this path. Local server configuration, OS trust and existing native provider trust are still required; this is not an OS-level sandbox.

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
| Classical ML intent classification | Implemented — Experimental |
| Multilingual intent intelligence | Implemented — Experimental |
| Two-stage intent classification | Implemented — Experimental |
| ML inference optimization | Initial implementation completed |
| Independent ML evaluation | Pending |
| Entity extraction | Implemented |
| Hybrid intelligence architecture | Implemented |
| Contextual conversation intelligence | Implemented — Experimental |
| Desktop application automation | Implemented — limited Windows support |
| File and directory management | Implemented — development, typed-only |
| System control automation | Implemented — Windows, power simulations only |
| Browser automation | Implemented — typed-only, restricted HTTPS navigation |
| Hardware and peripheral intelligence | Implemented — Windows |
| Persistent facts and preferences | Implemented — opt-in, typed-only |
| Automatic personalized context retrieval | Planned |
| Adaptive personality and explicit personal context | Implemented — bounded, opt-in templates |
| Native Indian multilingual voice and social variants | Implemented — Windows, bounded lexical processing |
| Expressive local multilingual neural speech | Planned |
| General conversational reasoning | Implemented — bounded typed and desktop spoken advisory |
| Multi-turn generative context | Implemented — opt-in, bounded lexical selection |
| Secure read-only executive diagnostics | Implemented — narrow typed scope, deterministic authorization |
| Affect-aware supportive dialogue | Implemented — bounded text cues, experimental |
| Sustained diagnostic follow-up | Planned |
| Proactive recommendations | Planned |
| Graphical user interface | Implemented — PySide6 |
| Human-centered desktop interaction and tray integration | Implemented |
| Final optimization and deployment | Completed on development machine |

## Version History

### v1.0.0 — Desktop Intelligence and Windows Deployment

- Completed the initial desktop application and deployment cycle.
- Added desktop chat, avatar, voice bridge, preferences, tray integration and Windows packaging.
- Hardened multilingual advisory routing, identity, privacy and temporary context handling.
- Final regression: 2,402 passed, 3 skipped, 708 subtests.
- Final acceptance: 270 requests, 50 automatic passes, 220 review cases, zero automatic failures.
- Installed executable verified against the production build on Windows 11.

### v0.19.0 — Emotional Intelligence and Humanized Communication

- Added uncertainty-aware multilingual affect signals and bounded advisory guidance.
- Refined respectful dialogue, exact progress rendering and contextual clarification.
- Expanded local Hinglish speech pronunciation mapping while preserving displayed content.
- Added 47 passing tests: 2234 passed, 3 skipped, 702 subtests in 12.74 seconds. No broken requirements.
- 58/58 synthetic fixture agreement; independent affect accuracy, naturalness and general reasoning quality remain unverified.
- Native desktop GUI, interruption and expressive local neural voices remain planned.

### v0.18.0 — Contextual Reasoning and Executive Intelligence

- Added opt-in bounded multi-turn working memory, selective lexical relevance and context controls.
- Added narrow read-only diagnostic planning, deterministic authorization, native execution, evidence aggregation and concise/detailed local communication.
- Added 79 passing tests: 2187 passed, 3 skipped, 540 subtests in 12.98 seconds; 50 focused executive tests and 53 subtests in 0.29 seconds. No broken requirements.
- Synthetic context selection 8/8 versus 1/8 recent-only baseline, with 69.80% fewer history bytes. Live context demonstration completed three of four requests; translation was incomplete.
- Windows deterministic full performance diagnostic median 135.89 ms; concise rendering reduced 27.89–41.46% of characters on eight synthetic cases.
- No dependencies added. Free-form emotion inference, natural neural Hinglish pronunciation, sustained diagnostic follow-up, richer desktop UI and standalone distribution remain future work.

### v0.17.0 — Local Generative Intelligence and Advisory Conversation

- Added bounded local inference with Qwen3.5/Qwen3 4B allowlist and an opt-in single-turn advisory fallback.
- Preserved native command routing, permission checks and protected memory/profile handling; offline-only generated voice.
- Added multilingual prompting, configurable bounded model residency, malformed stream rejection and an AI-assisted synthetic evaluation seed.
- Added 35 passing tests: 2108 passed, 3 skipped, 467 subtests in 9.81 seconds; 35 focused tests and 118 subtests in 0.26 seconds. No broken Python requirements.
- Two 14-case inference runs completed 28/28 requests; subsequent median latency 2.24–2.28 seconds and throughput approximately 49 tokens/s. Completion does not establish answer quality.
- No new Python dependencies; external Ollama and model weights required. Hindi factual consistency, Hinglish pronunciation, multi-turn context and expressive speech remain development priorities.

### v0.16.0 — Multilingual Voice and Conversational Intelligence

- Enabled offline-only speech for trusted personalized social replies without exposing private memory/profile/context output to TTS.
- Added conservative lexical Hinglish detection and speech normalization, 62 social phrases and bounded response rotation.
- Integrated WinRT India English/Hindi speech through local PowerShell; retained SAPI fallback and corrected Python 3.12 playback compatibility.
- Implemented reusable worker with local process recovery and cleanup; warm synthesis speedups of 25.10x–53.60x on synthetic language samples.
- Added 106 passing tests (5.39% growth over v0.15.0); Windows worker-validation regression: 2073 passed, 3 skipped, 349 subtests.
- No new Python dependencies. Conventional Indian voices are clearer but still robotic; expressive local neural speech remains planned.

### v0.15.0 — Adaptive Personality and Personal Context Intelligence

- Added persistent communication profiles, explicit scoped context lookup, adaptive language hints, contextual forms of address and situation-aware humor.
- Integrated local typed-only profile management and social responses while preserving existing security and automation paths.
- Hardened preference mutation against stale snapshots, context duplicate ambiguity, opt-out variants and concurrent banter generation.
- Verified batched retrieval equivalence: 5.56x for eight profile keys and 2.26x for three context keys on the development laptop.
- Added 141 passing tests (7.72% growth over v0.14.0): 1967 passed, 3 skipped, 331 subtests passed in 11.11 seconds. No broken requirements.
- No new third-party dependencies.

### v0.14.0 — Persistent Memory Intelligence

- Added transactional SQLite storage, FTS5 search and explicit persistent facts/preferences.
- Added typed-only memory commands, confirmation gates, revision/generation checks and text-only responses.
- Added database/index integrity maintenance, privacy hardening and exact ranking comparison benchmarks.
- Verified real-world save, search, update, persistence after restart and confirmed forgetting.
- Added 181 passing tests (11.00% growth over v0.13.0): 1826 passed, 3 skipped, 168 subtests passed in 10.57 seconds; pip check clean.
- No new third-party dependencies.

### v0.13.0 — Browser Automation and Hardware Intelligence

- Secure registered browser navigation and confirmed custom HTTPS URLs/searches.
- Cached hardware discovery, live GPU telemetry and native peripheral inventories.
- SetupAPI optimization, bounded summary/detailed output and deterministic integration.
- 312 additional passing tests (23.41% growth): 1645 passed, 3 skipped in 7.15 seconds; pip check clean.
- 105 targeted integration/hardening tests passed in 0.14 seconds; final handler demonstration 9/9.


### v0.12.0 — System Control Intelligence and Native Performance Optimization

- 23 canonical system-control command patterns, including numeric command families.
- Native volume and internal display control, battery and resource diagnostics.
- PDH process retrieval with WMI and psutil fallbacks; 30.64x and 27.21x integrated median speedups.
- Typed-only modifications, readback verification and confirmation-gated power simulations.
- Initial CPU sampling correction and malformed-command hardening.
- 274 additional passing tests; 1333 passed and three skipped in total.
- Added Windows Pycaw dependency; no further dependencies required for process optimization.

### v0.11.0 — File and Directory Intelligence

- Twelve deterministic typed filesystem command families with explicit root authorization.
- Bounded recursive discovery, metadata inspection and controlled file operations.
- Two-stage candidate filtering and final path verification with top-K ranking.
- 18.39x unrestricted search speedup on the 5,000-file development benchmark.
- 205 additional passing automated tests; 1059 passed and three skipped in total.
- No additional dependencies; existing ML suggestion-only policy retained.

### v0.10.0 — Secure Desktop Automation and Process Intelligence

- Eight approved applications and forty additional canonical commands.
- Secure executable discovery and shell-free application launching.
- Verified process and window inventory, with controlled window operations.
- Two-stage process filtering and fresh identity checks.
- 47.54x uncached process scanner speedup on the development machine.
- 110 additional passing tests; 854 passed and one skipped in total.
- Existing suggestion-only ML and context execution policy retained.

### v0.9.0 — Hybrid Intelligence and Context Awareness

- Multilingual entity extraction and structured intent representation.
- Short-term context with expiration and session isolation.
- Unified suggestion-only hybrid intelligence routing.
- Lightweight linguistic guard and deferred ML imports.
- Approximately 414x contextual cold-start speedup on the development benchmark.
- Existing V4 model compatibility verified without retraining.
- 419 additional automated tests; 744 passing tests in total.
- No additional dependencies.

### v0.8.0 — Multilingual ML Intent Intelligence

- Classical machine learning-based intent classification.
- English, Hindi and Hinglish intent recognition.
- Multilingual dataset engineering.
- Contrastive example-based dataset enrichment.
- Final training dataset containing 3,742 samples.
- Hybrid word-level and character-level TF-IDF features.
- Two-stage Logistic Regression and Linear SVM architecture.
- Context-aware input filtering.
- Scope probability-based rejection.
- Decision score and margin-based rejection.
- Evaluation of 25,306 threshold configurations across development experiments.
- Optimized local CPU inference.
- Mean classifier inference latency of approximately 1.11 ms.
- P95 classifier inference latency of approximately 1.46 ms.
- Lazy model initialization.
- Secure suggestion-only command routing.
- Experimental ML feature configuration.
- 74 additional automated tests.
- 325 passing automated tests.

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
- Multilingual ML intent recognition is restricted to 12 supported intents.
- ML training data is primarily synthetic and manually authored.
- Unknown-request rejection remains below the intended 95% development target.
- Semantically similar unsupported requests may produce incorrect command suggestions.
- Requests involving external locations or other devices may be incorrectly interpreted as local system requests.
- The context guard cannot reliably identify every unsupported semantic context.
- The V4 development benchmark was used during optimization and is not an independent test dataset.
- Fresh independent ML evaluation remains pending.
- ML predictions cannot directly execute commands.
- The custom wake word and trained ML models are not currently distributed with the repository.
- Explicit persistent facts and preferences are implemented; automatic contextual memory and broader automation remain under development.
- The current application primarily targets Windows.
- Context resolution supports a limited set of follow-up phrases and read-only system commands.
- Entity extraction is heuristic and does not establish authorization or reliable full semantic understanding.
- First ML routing request measured approximately 1.54 seconds after deferred initialization.
- CPU utilization sampling remains blocking.
- Context lifecycle tests use simulated hardware; live voice reliability requires further evaluation.
- Fresh-clone reproducibility has not yet been verified.

### Desktop automation limitations

- Executable path verification does not establish binary authenticity or eliminate filesystem replacement races.
- Process and window identity revalidation reduces but does not eliminate PID/HWND reuse and time-of-check/time-of-use races.
- Central close authorization is application-level, not bound to a specific window identity before confirmation.
- Windows foreground restrictions, multiple windows and packaged application layouts may prevent operations.
- Successful live graceful closure remains unverified in the supplied logs; no forced termination is implemented.
- The skipped test concerns symlink behavior on the development environment. Fresh-clone reproduction remains pending.

### Filesystem intelligence limitations

- Path validation and identity checks reduce but do not eliminate filesystem replacement races. Authorization is not an OS-enforced sandbox.
- Protected-name filtering cannot identify every sensitive file. Windows junction-specific tests and live symbolic-link validation remain pending.
- Interrupted copying can leave a partial destination file; automatic rollback is not implemented.
- If a shortlisted candidate fails final verification, results may be incomplete rather than replenished.
- Search is bounded and does not maintain a persistent index; larger datasets have not been benchmarked.
- Filesystem commands are typed-only and use strict syntax; no permanent deletion, overwrite or arbitrary executable opening is supported.
- The three skipped tests remain outstanding; a permanent safe test-directory fixture and fresh-clone reproduction are pending.

### System control limitations

- Brightness control targets supported internal WMI displays, not arbitrary external monitors. Hardware writes may succeed even if readback fails; native calls may exceed polling deadlines.
- Audio control targets the default endpoint; device changes and hardware quantization can affect verification.
- Battery telemetry is hardware-dependent; capacity-based health can exceed 100%, and runtime estimates fluctuate with load.
- PDH uses English counter names and fresh instance enumeration. Process churn, inaccessible records and instance-name changes can affect coverage and identity consistency. Fallbacks may be slower; no guaranteed sub-100 ms deadline is provided.
- Working-set memory is not unique private memory; shared pages may be counted across processes.
- The first resource snapshot includes a 100 ms CPU sample; later nonblocking samples depend on elapsed time.
- System-control authorization is a separate deterministic handler, not a complete OS security boundary. Power operations remain simulations. Malformed nonnumeric commands can receive a generic numeric-parameter error.
- Three skipped tests and fresh-clone reproducibility remain outstanding.

### Browser and hardware limitations

- URL validation does not inspect DNS resolution, redirects or destination content; it is not a network security boundary. Browser history, cookies and credentials are not accessed.
- Windows hardware providers are best effort; WMI calls can block, and NVIDIA telemetry depends on a supported native utility. Integrated GPU dedicated VRAM may be unavailable.
- USB records are grouped device/interface entries, not a physical USB device count. PortAudio endpoints may be duplicated across host APIs, names may be truncated and hotplug visibility may lag.
- Network link rates are not measured internet throughput. Unavailable link speeds may display awkward wording.
- Three skipped tests remain; fresh-clone and cross-machine reproduction are pending. Final formatting was verified directly through the handler, not a new end-to-end terminal run.

### Persistent memory limitations

- SQLite storage is plaintext. Do not store sensitive data; screening is heuristic.
- Deleting records and enabling secure-delete do not guarantee erasure from backups, storage media, terminal history or logs.
- FTS5 availability is build-dependent. Exact and prefix search remain available without FTS5; keyword search requires it.
- BM25 search is lexical, not semantic embedding retrieval. Broad search remains above the 50 ms development target on the synthetic fixture.
- Integrity verification is manual and potentially expensive, and does not automatically repair corrupted data.
- Confirmation and provenance checks are application-level controls, not an OS authentication or security isolation boundary.
- No automatic conversation capture, memory-based intent execution or voice memory access is implemented. Three skipped tests and fresh-clone/cross-machine validation remain outstanding.

### Personality and personal context limitations

- Typed social interactions use an exact phrase allowlist; informal variations such as "how are u" may fall through to the legacy unsupported-command response.
- General-purpose conversation, reasoning, free-form multilingual translation and autonomous proactive recommendations are not implemented by the personalization layer.
- Startup greetings, goodbye messages, non-personalized system commands and spoken social interactions retain legacy behavior.
- Profile and context data remain in the unencrypted local database. Spoken personalization commands remain disabled; bounded typed social templates can be spoken offline, but profile/context values remain text-only; the explicit local output boundary does not cover OS access, terminal history, underlying speech recognition or backups.
- Lexical context selection is limited to fixed topics/fields and supported opt-out phrasings. It is not semantic retrieval.
- Humor cooldown is in-process, not persisted across restarts. No cache of personal context is used.
- Context retrieval has variable tail latency; results reflect a single development machine, not broad deployment validation.

### Multilingual voice and conversational limitations

- Current Roman Hindi normalization is a finite lexical map with heuristic detection. Unsupported spellings, code-switching and technical terms can be misclassified or pronounced awkwardly.
- WinRT Indian voice availability and speech quality depend on installed Windows language components and configuration. Heera/Kalpana are intelligible but robotic; the project does not provide expressive neural voice synthesis offline yet.
- First synthesis still incurs process initialization. Persistent warm speedups were measured on one laptop with short synthetic phrases; long text, driver behavior and device changes may differ.
- Worker timeout covers request I/O after process creation; OS process launch, cleanup and synchronous audio playback do not have a universal wall-clock deadline. Application-level process isolation is not an OS security boundary.
- Social phrase recognition is a bounded, typed-only opt-in route; it does not implement arbitrary LLM reasoning, task follow-ups or autonomous actions. Compound non-social inputs continue through existing routing/security policies.
- No audio cache or conversation history is retained by the worker. This does not protect against OS memory inspection, terminal history or independently enabled logging/backups.

### Local generative intelligence limitations

- Bounded typed and desktop spoken advisory generation; optional ephemeral context is retained for eligible typed requests only. No unrestricted LLM tool execution, automatic persistent-memory retrieval, multimodal reasoning or live streamed presentation.
- The fallback admission filter is heuristic and intentionally conservative. It cannot reliably distinguish every intent.
- Model responses may hallucinate, misinterpret Hindi technical vocabulary, switch languages, use awkward grammar or make unsupported claims. They are not authoritative.
- Emotional support combines bounded text-cue heuristics and prompt guidance, not validated emotion recognition, diagnosis, or human-like emotional awareness.
- Offline TTS still uses finite Hinglish normalization and conventional Windows speech voices; long replies may exceed the speech length limit.
- The 14-case synthetic evaluation seed is not independent human-validated data and was not used to train a model. Performance results are from one machine and two runs; no quality accuracy percentage or universal latency guarantee.
- Local residency, hardware utilization, token generation and first-request performance vary. Transport deadline checks do not guarantee a hard wall-clock deadline.

### Working memory and executive limitations

- Lexical overlap and supported discourse anchors do not solve general semantic relevance, long-term memory, multilingual coreference or ambiguity. Byte caps are not guaranteed token caps. Earlier generated content is unverified.
- One live translation example ended incomplete; no language quality or context accuracy claim beyond the fixed selection fixture.
- Only seven registered read-only diagnostic tools with narrow typed scopes are available. Natural language admission is intentionally narrow; malformed requests are rejected. Optional model planning can select a subset of allowed evidence, may be slow on first use, and is disabled by default.
- Single snapshots and RSS rankings cannot establish root cause; storage capacity is not storage throughput. CPU/RAM/disk warning thresholds are heuristics, not validated predictors of system slowdown. Provider latency and availability vary. There is no hard end-to-end diagnostic deadline.
- Humanized diagnostics currently use deterministic templates. The presented next question is a suggestion, not a persistent diagnostic conversation or permission to execute more tools. Natural Hinglish voice and broader emotion-aware reasoning remain limitations.
- Evidence is not supplied to the model or saved as conversation memory. Terminal output/history and underlying OS/provider caches are outside application control.

### Affect-aware dialogue limitations

- Cue matching is heuristic and stateless; it cannot establish emotion, reliably identify sarcasm or distress, diagnose a condition or replace human support. Evidence labels are not calibrated probabilities.
- Exact progress grammar supports limited English and Hinglish user reports; counts are user-reported and not independently verified. Unsupported arithmetic and free-form follow-ups can still be wrong.
- Affect hints guide tone only. They never grant permissions. General generation can misinterpret even correct context, as observed in the live follow-up about completed tasks.
- Finite phonetic mappings cannot guarantee arbitrary Hinglish pronunciation, pacing or emotional expressiveness. Windows Heera and Kalpana remain conventional synthetic voices. Human listening ratings are pending.
- The 58-case seed and regression code include AI-assisted contributions. Do not publish private conversation or emotion logs without explicit informed consent and de-identification. Independent human-authored evaluation remains planned.

### Desktop release limitations

- The unsigned installer can be rejected by Windows application-control policies. No cross-machine compatibility or independent security certification is claimed.
- Ollama, Qwen weights and initial Whisper weight downloads are external prerequisites. Local model assets are excluded from the source repository; packaged builds may include project-specific wake and intent artifacts.
- The avatar uses approximate audio-driven animation. Multilingual recognition and generated technical answers remain imperfect.
- The 220 REVIEW responses are not automatic passes. Full human quality assessment, installed preference persistence and live microphone acceptance remain incomplete.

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

Surya Rathore leads the AURIX project and its local testing and engineering decisions. AI-assisted development and synthetic evaluation contributions are acknowledged; the project does not claim sole human authorship of generated code or datasets, or authorship of third-party models. Ollama, Qwen models, Windows components and other dependencies retain their respective upstream ownership and license terms; model weights are not redistributed here.

## Project Status

AURIX v1.0.0 marks the completion of the initial personal AI assistant development cycle. The Windows application has been built, installed and verified on the development machine. Historical experimental results remain documented for reproducibility and future research.

Future work may address independent evaluation, trusted code signing, speech quality and broader compatibility. These are not claims of completed functionality in v1.0.0.

---

**AURIX — Intelligence engineered for interaction.**
