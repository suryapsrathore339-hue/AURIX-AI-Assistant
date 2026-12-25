# Day 17 Phase 2 — User profile intelligence
Overlay onto AURIX v0.14.0. No schema change, new third-party packages, version
change or CLI integration yet. Existing memory APIs remain intact. The new
bounded get_many/recall_many APIs perform a single parameterized exact-key
query, preserving opt-in and typed provenance.

Eight communication settings use the profile.* namespace in the existing
memory database. Only records of kind preference with allowlisted values
are applied. Unknown or malformed settings do not become instructions.
No names, habits or personal details are inferred or recorded automatically.

ProfileController requires two opt-ins: the profile controller itself and
the existing memory controller. All explicit changes delegate confirmation
to the existing memory controller; set/reset first read the existing record,
which can initialize an empty opted-in database even if the change is later
cancelled. Reads have no persistent preference cache. Reset deletes the
specific preference and falls back to the immutable default. Concurrent
changes may return a conflict; no automatic retries of writes. A direct
memory command can still edit profile.* keys, but invalid values are ignored
by the profile view. Communication preferences do not grant permissions.

Run:
    python -m pytest tests/test_personalization_profile.py -q
    python -m scripts.benchmark_personalization_profile

The benchmark uses an automatically removed synthetic database. Its
confirmation callback is simulated and must not be used for real user writes.
No new CLI commands or automatic use of stored profiles until integration.

Supported values now include contextual addressing (Sir / Mr. Rathore),
adaptive humor and detail, proactive suggestions, relationship style and
constructive correction. Settings are communication preferences only:
proactive never authorizes execution, correction cannot override factual
accuracy, emergency humor suppression is planned for Phase 4. Generic
defaults are retained in source; the personal settings must be saved
explicitly to local memory. Phase 5 will wire the preferences into actual
conversation handling. The synthetic benchmark exercises all eight fields.
