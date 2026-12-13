
import subprocess
import sys

import pytest

from aurix.intelligence.text_utils import (
    normalize_text,
    tokenize_text,
)


@pytest.mark.parametrize(
    "text,expected",
    [
        ("  CHECK BATTERY  ", "check battery"),
        ("CPU???", "cpu"),
        ("RAM   usage", "ram usage"),
        ("Don\u2019t check", "don't check"),
        ("Hello, AURIX!", "hello aurix"),
        ("\uff23\uff30\uff35", "cpu"),
        ("बैटरी बताओ।", "बैटरी बताओ"),
        ("RAM kitni hai?", "ram kitni hai"),
        ("", ""),
        ("   ", ""),
    ],
)
def test_normalization(text, expected):
    assert normalize_text(text) == expected


@pytest.mark.parametrize(
    "text,expected",
    [
        ("check battery", ["check", "battery"]),
        ("बैटरी बताओ", ["बैटरी", "बताओ"]),
        ("ram kitni hai", ["ram", "kitni", "hai"]),
        ("", []),
    ],
)
def test_tokenization(text, expected):
    assert tokenize_text(text) == expected


@pytest.mark.parametrize(
    "module",
    [
        "aurix.intelligence.text_utils",
        "aurix.intelligence.guard",
    ],
)
def test_lightweight_import(module):

    code = f"""
import importlib
import sys

importlib.import_module({module!r})

heavy = ("numpy", "scipy", "sklearn")

loaded = [
    name for name in sys.modules
    if name.split(".")[0] in heavy
]

assert not loaded, loaded
"""

    result = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    "text",
    [
        "CHECK BATTERY!",
        "बैटरी बताओ।",
        "Don't check RAM",
        "RAM kitni hai?",
        "",
    ],
)
def test_backward_compatible_normalization(text):

    from aurix.intelligence.features import (
        normalize_text as legacy_normalize,
    )

    assert legacy_normalize(text) == normalize_text(text)


def test_backward_compatible_tokenization():

    from aurix.intelligence.features import (
        tokenize_text as legacy_tokenize,
    )

    assert legacy_tokenize("check battery") == [
        "check",
        "battery",
    ]
