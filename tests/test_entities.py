
import pytest

from dataclasses import FrozenInstanceError

from aurix.intelligence.entities import (
    Entity,
    EntityType,
    EntityExtractor,
    normalize_entity_text,
)


@pytest.fixture
def extractor():
    return EntityExtractor()


def extract_pairs(extractor, text):
    return [
        (entity.type, entity.value)
        for entity in extractor.extract(text)
    ]


# ==========================================
# Application extraction
# ==========================================

@pytest.mark.parametrize(
    "text,expected",
    [
        ("Open Google Chrome", "chrome"),
        ("Open Chrome", "chrome"),
        ("Open VS Code", "vscode"),
        ("Open Visual Studio Code", "vscode"),
        ("Launch Notepad", "notepad"),
        ("Open Calculator", "calculator"),
        ("Launch Microsoft Edge", "edge"),
        ("Open Mozilla Firefox", "firefox"),
        ("Open File Explorer", "file_explorer"),
        ("Open Task Manager", "task_manager"),
        ("Open PowerShell", "terminal"),
        ("क्रोम खोलो", "chrome"),
        ("नोटपैड खोलो", "notepad"),
        ("Chrome kholo", "chrome"),
    ],
)
def test_application_extraction(
    extractor, text, expected
):
    assert extract_pairs(extractor, text) == [
        (EntityType.APPLICATION, expected)
    ]


# ==========================================
# System resource extraction
# ==========================================

@pytest.mark.parametrize(
    "text,expected",
    [
        ("Check CPU", "cpu"),
        ("Processor usage", "cpu"),
        ("Check RAM", "ram"),
        ("Memory usage", "ram"),
        ("Battery status", "battery"),
        ("Available storage", "disk"),
        ("Check disk", "disk"),
        ("Increase volume", "volume"),
        ("Change brightness", "brightness"),
        ("Check GPU", "gpu"),
        ("System uptime", "uptime"),
        ("मेरी बैटरी कितनी है", "battery"),
        ("प्रोसेसर की जानकारी", "cpu"),
        ("Meri RAM kitni hai", "ram"),
    ],
)
def test_resource_extraction(
    extractor, text, expected
):
    assert extract_pairs(extractor, text) == [
        (EntityType.SYSTEM_RESOURCE, expected)
    ]


# ==========================================
# Percentage extraction
# ==========================================

@pytest.mark.parametrize(
    "text,expected",
    [
        ("50%", 50),
        ("0%", 0),
        ("100%", 100),
        ("75 percent", 75),
        ("12.5%", 12.5),
        ("80 percentage", 80),
        ("५० प्रतिशत", 50),
    ],
)
def test_valid_percentage(
    extractor, text, expected
):
    assert extract_pairs(extractor, text) == [
        (EntityType.PERCENTAGE, expected)
    ]


@pytest.mark.parametrize(
    "text",
    [
        "101%",
        "150%",
        "-20%",
        "100.5%",
        "-0.5%",
        "999 percent",
    ],
)
def test_invalid_percentage(extractor, text):
    assert extractor.extract(text) == ()


# ==========================================
# Duration extraction
# ==========================================

@pytest.mark.parametrize(
    "text,expected",
    [
        ("10 seconds", 10),
        ("2 minutes", 120),
        ("1 hour", 3600),
        ("1.5 hours", 5400),
        ("0.5 minutes", 30),
        ("5 secs", 5),
        ("3 mins", 180),
        ("2 hrs", 7200),
        ("5 मिनट", 300),
        ("10 सेकंड", 10),
        ("2 घंटे", 7200),
        ("24 hours", 86400),
    ],
)
def test_valid_duration(
    extractor, text, expected
):
    assert extract_pairs(extractor, text) == [
        (EntityType.DURATION, expected)
    ]


@pytest.mark.parametrize(
    "text",
    [
        "0 seconds",
        "-5 seconds",
        "25 hours",
        "100 hours",
        "0 minutes",
    ],
)
def test_invalid_duration(extractor, text):
    assert extractor.extract(text) == ()


# ==========================================
# Filename extraction
# ==========================================

@pytest.mark.parametrize(
    "text,expected",
    [
        ("Find report.pdf", "report.pdf"),
        ("Open main.py", "main.py"),
        ("Find data.csv", "data.csv"),
        ("Open config.json", "config.json"),
        ("Find archive.zip", "archive.zip"),
        ('Open "Project Report.pdf"',
         "project report.pdf"),
        ("Find backup.tar.zip", "backup.tar.zip"),
        ("Open chrome.py", "chrome.py"),
    ],
)
def test_filename_extraction(
    extractor, text, expected
):
    assert extract_pairs(extractor, text) == [
        (EntityType.FILENAME, expected)
    ]


# ==========================================
# Reference extraction
# ==========================================

@pytest.mark.parametrize(
    "text,expected",
    [
        ("Close it", "object_reference"),
        ("Open that", "object_reference"),
        ("Check this", "object_reference"),
        ("इसे खोलो", "object_reference"),
        ("isko kholo", "object_reference"),
        ("Check again", "repeat"),
        ("Check once more", "repeat"),
        ("dobara check karo", "repeat"),
        ("फिर से खोलो", "repeat"),
    ],
)
def test_reference_extraction(
    extractor, text, expected
):
    assert extract_pairs(extractor, text) == [
        (EntityType.REFERENCE, expected)
    ]


# ==========================================
# Multiple entities
# ==========================================

def test_multiple_applications(extractor):
    assert extract_pairs(
        extractor,
        "Open Chrome and Notepad",
    ) == [
        (EntityType.APPLICATION, "chrome"),
        (EntityType.APPLICATION, "notepad"),
    ]


def test_multiple_resources(extractor):
    assert extract_pairs(
        extractor,
        "Check CPU and RAM",
    ) == [
        (EntityType.SYSTEM_RESOURCE, "cpu"),
        (EntityType.SYSTEM_RESOURCE, "ram"),
    ]


def test_resource_and_percentage(extractor):
    assert extract_pairs(
        extractor,
        "Set volume to 50%",
    ) == [
        (EntityType.SYSTEM_RESOURCE, "volume"),
        (EntityType.PERCENTAGE, 50),
    ]


def test_multiple_references(extractor):
    assert extract_pairs(
        extractor,
        "Check it again",
    ) == [
        (EntityType.REFERENCE, "object_reference"),
        (EntityType.REFERENCE, "repeat"),
    ]


def test_multiple_entity_categories(extractor):
    assert extract_pairs(
        extractor,
        "Open Chrome after 5 seconds",
    ) == [
        (EntityType.APPLICATION, "chrome"),
        (EntityType.DURATION, 5),
    ]


# ==========================================
# Matching and deduplication
# ==========================================

def test_longest_alias_priority(extractor):
    entities = extractor.extract(
        "Open Google Chrome"
    )

    assert len(entities) == 1
    assert entities[0].text == "google chrome"


def test_filename_priority(extractor):
    assert extract_pairs(
        extractor,
        "Find chrome.py",
    ) == [
        (EntityType.FILENAME, "chrome.py")
    ]


def test_duplicate_entities(extractor):
    assert extract_pairs(
        extractor,
        "Battery battery battery",
    ) == [
        (EntityType.SYSTEM_RESOURCE, "battery")
    ]


def test_alias_deduplication(extractor):
    assert extract_pairs(
        extractor,
        "CPU and processor",
    ) == [
        (EntityType.SYSTEM_RESOURCE, "cpu")
    ]


@pytest.mark.parametrize(
    "text",
    [
        "programming",
        "chromebook",
        "capital",
        "with",
        "processorless",
        "ramification",
    ],
)
def test_word_boundaries(extractor, text):
    assert extractor.extract(text) == ()


# ==========================================
# Input validation
# ==========================================

@pytest.mark.parametrize(
    "text",
    [
        "",
        "   ",
        "\n\t",
        None,
        123,
        [],
        {},
        "a" * 501,
    ],
)
def test_invalid_input(extractor, text):
    assert extractor.extract(text) == ()


def test_unknown_input(extractor):
    assert extractor.extract(
        "What is the capital of India?"
    ) == ()


def test_case_insensitivity(extractor):
    assert extract_pairs(
        extractor,
        "OPEN GOOGLE CHROME",
    ) == [
        (EntityType.APPLICATION, "chrome")
    ]


def test_unicode_normalization(extractor):
    assert extract_pairs(
        extractor,
        "ＣＰＵ",
    ) == [
        (EntityType.SYSTEM_RESOURCE, "cpu")
    ]


# ==========================================
# Data integrity
# ==========================================

def test_entity_immutability(extractor):
    entity = extractor.extract("battery")[0]

    with pytest.raises(FrozenInstanceError):
        entity.value = "cpu"


def test_immutable_result(extractor):
    result = extractor.extract("battery")

    assert isinstance(result, tuple)
    assert isinstance(result[0], Entity)


def test_entity_positions(extractor):
    text = "Open Google Chrome"
    normalized = normalize_entity_text(text)

    entity = extractor.extract(text)[0]

    assert entity.start == 5
    assert entity.end == 18

    assert (
        normalized[entity.start:entity.end]
        == entity.text
    )


def test_entity_order(extractor):
    entities = extractor.extract(
        "Open Chrome after 10 seconds"
    )

    positions = [
        entity.start for entity in entities
    ]

    assert positions == sorted(positions)


def test_stateless_extraction(extractor):
    extractor.extract("Open Chrome")

    assert extractor.extract("Hello") == ()
