# AURIX Day 16 Phase 5 — core memory integration

Overlay onto the verified Day 16 Phase 4 code and v0.13.0 source export.
Existing config version remains 0.13.0 until the release phase.

The only new environment variable is AURIX_MEMORY_ENABLED, default false.
Set it true explicitly in the current PowerShell process to opt in:

    $env:AURIX_MEMORY_ENABLED = "true"
    python main.py

The persistent file is ~/.aurix/memory.sqlite3 (Windows: under the current
user's home directory), outside the repository. Directory creation occurs
only with opt-in; database creation is lazy. Back up any existing database
while closed before upgrading. Do not store sensitive data. The file is
plaintext and user OS permissions are relied upon. Disable memory with
$env:AURIX_MEMORY_ENABLED = "false" and restart; disabling retains saved data.

Commands, typed only:

    memory status
    remember preference language as Python
    recall language
    update language to C++
    search memories C
    prefix memories lang
    show memories
    forget language

Basic remember defaults to fact; use the optional preference keyword for
preferences. The first standalone 'as' or 'to' is the delimiter. Use dotted
keys if a key would itself contain the delimiter. Values retain their case.
All writes require exact YES confirmation using the existing terminal
confirmation callback. Reserved malformed commands are intercepted before
the hybrid router. Reads and writes require typed provenance, not text
claimed to be typed. Memory commands are never registered in ML routing.
Typed memory responses are marked with a string subclass and displayed
as literal Rich Text directly, without normal response handling/TTS.
Both voice paths refuse recognized memory commands before dispatch and
suppress their normal transcript print. This does not establish privacy
guarantees for underlying recognition modules, OS terminal history,
screen recordings, external logs, or other clients that call process_command.
Future clients must respect the marker and not log or speak its content.

## Verification

    python -m pytest tests/test_memory_parser.py tests/test_memory_integration.py -q
    python -m scripts.benchmark_memory_parser

All standalone memory tests and parser/handler tests were run with the
provided overlays in Python 3.12 Linux. Core/CLI integration tests require
the complete repository and Windows dependencies, which are on your machine.
All changed Python modules were compiled locally.
