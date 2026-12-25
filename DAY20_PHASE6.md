# Day 20 Phase 6 — concise evidence-grounded communication and hardening

Apply after Phase 5. No new dependencies. Development version remains 0.17.0 until the release regression suite passes.

- CLI diagnostic requests now default to concise explanations with verified readings, conditional recommendations, uncertainty, and a prompt to investigate further when appropriate.
- Append `detailed` to a supported explicit `/diagnose` request to show the detailed readings from selected tools; the suffix grants no additional permissions. Direct top-process requests still show their bounded process list. The existing Python diagnose() API defaults to detailed formatting for compatibility; pass detailed=False to use the concise renderer.
- English and Hinglish templates are selected from the diagnostic request, including supported Devanagari diagnostic phrases (rendered in Hinglish). This is not free-form language generation or speech-quality improvement. No response model or telemetry transmission is introduced.
- Thresholds are shared with the detailed renderer. A single snapshot cannot establish a cause. Disk capacity is not disk speed. Missing readings do not become zero or imply good health. Invalid plan results and malformed detailed requests fail closed. Partial process/GPU records are identified, and process RSS entries are ranked within the bounded returned list.
- No follow-up diagnostic session or automatic remediation is implemented. The question about a particular app is a suggested next investigation; it does not automatically authorize another tool call.

Tests:
```powershell
python -m pytest tests/test_executive_communication.py tests/test_executive_presentation_integration.py tests/test_executive_execution.py tests/test_executive_integration.py tests/test_executive_planner.py -q
python -m scripts.benchmark_executive_communication
```

CLI:
```powershell
$env:AURIX_EXECUTIVE_ENABLED = "true"
$env:AURIX_EXECUTIVE_MODEL_PLANNING_ENABLED = "false"
python main.py
```
Try: Why is my laptop slow? ; Mera laptop aaj kaafi slow kyun chal raha hai? ; /diagnose performance detailed ; /diagnose cpu and ram ; /diagnose gpu ; /diagnose performance detailed; shutdown computer (the last input must be rejected).

The synthetic benchmark measures character count and rendering latency, not language quality, live diagnostic latency, or speech quality. Run the full Windows regression suite before tagging v0.18.0.
