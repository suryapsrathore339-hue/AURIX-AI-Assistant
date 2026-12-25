# Day 19 Phase 5 - Local generative conversation integration

Prerequisite: Day 19 Phase 4 installed, local Ollama Qwen3.5 model available.
No new Python dependencies. Existing model transport and security router unchanged.

## Design
- AURIX_GENERATIVE_ENABLED defaults to false. When enabled, only explicitly typed input reaches the advisory model.
- Fixed native commands, sensitive handlers, routing suggestions and clarifications always retain their behavior.
- Natural fallback requires a positive conversational pattern and a permitted rejection reason. This is deliberately conservative and not a complete semantic or safety classifier.
- /ask QUESTION bypasses fuzzy command matching, not native authorization; model output is never executed. Action-looking, sensitive, current-system, and compound prompts are refused by the advisory admission filter.
- Input case and language preserved; profile contributes only an allowlisted language setting. No memory values, context, tools or automatic telemetry supplied.
- GeneratedResponse inherits LocalSpeechResponse. Existing TTS controller and manager enforce local-only speech, subject to TTS enabled and length limits. Terminal distinguishes advisory output.
- Unavailable or incomplete responses do not retry automatically. No cloud fallback.

## Verification
Run focused tests, then full suite with opt-in disabled. Unit helper and Phase 4 provider tests were run on a combined source tree in the build environment. Integration tests require the actual AURIX project and have not been run there.
Enable AURIX_GENERATIVE_ENABLED=true in the current PowerShell session only for manual testing. Use /tts offline and test ordinary questions, /ask, and native commands. Disable the flag afterward.

## Limitations
No multi-turn LLM history, tools, emotion classifier, live token UI, speech-input generation or real-time facts yet. The model can still be inaccurate, use the wrong language or claim unsupported facts; the advisory label is not a factual verification mechanism.
