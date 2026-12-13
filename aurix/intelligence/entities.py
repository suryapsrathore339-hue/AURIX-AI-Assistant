
from __future__ import annotations

import re
import unicodedata

from dataclasses import dataclass
from enum import Enum


class EntityType(str, Enum):
    APPLICATION = "application"
    SYSTEM_RESOURCE = "system_resource"
    FILENAME = "filename"
    PERCENTAGE = "percentage"
    DURATION = "duration"
    REFERENCE = "reference"


@dataclass(frozen=True, slots=True)
class Entity:
    type: EntityType
    value: str | int | float
    text: str
    start: int
    end: int


APPLICATION_ALIASES = {
    "chrome": (
        "google chrome",
        "chrome",
        "क्रोम",
    ),
    "notepad": (
        "notepad",
        "नोटपैड",
    ),
    "vscode": (
        "visual studio code",
        "vs code",
        "vscode",
    ),
    "calculator": (
        "calculator",
        "calc",
        "कैलकुलेटर",
    ),
    "edge": (
        "microsoft edge",
        "edge",
    ),
    "firefox": (
        "mozilla firefox",
        "firefox",
    ),
    "file_explorer": (
        "file explorer",
        "windows explorer",
    ),
    "task_manager": (
        "task manager",
    ),
    "terminal": (
        "windows terminal",
        "terminal",
        "powershell",
    ),
}


RESOURCE_ALIASES = {
    "cpu": (
        "cpu",
        "processor",
        "प्रोसेसर",
        "सीपीयू",
    ),
    "ram": (
        "ram",
        "memory",
        "रैम",
        "मेमोरी",
    ),
    "battery": (
        "battery",
        "बैटरी",
    ),
    "disk": (
        "disk",
        "storage",
        "डिस्क",
        "स्टोरेज",
    ),
    "volume": (
        "volume",
        "sound",
        "वॉल्यूम",
        "आवाज़",
    ),
    "brightness": (
        "brightness",
        "ब्राइटनेस",
    ),
    "gpu": (
        "gpu",
        "graphics card",
        "जीपीयू",
    ),
    "uptime": (
        "uptime",
        "अपटाइम",
    ),
}


REFERENCE_ALIASES = {
    "object_reference": (
        "it",
        "that",
        "this",
        "इसे",
        "उसे",
        "इसको",
        "उसको",
        "isko",
        "usko",
        "wahi",
        "वही",
    ),
    "repeat": (
        "again",
        "once more",
        "repeat",
        "dobara",
        "phir se",
        "दोबारा",
        "फिर से",
    ),
}


PERCENTAGE_PATTERN = re.compile(
    r"(?<![\w.+-])"
    r"(?P<value>\d+(?:\.\d+)?)"
    r"\s*(?:%|percent\b|percentage\b|प्रतिशत)"
)


DURATION_PATTERN = re.compile(
    r"(?<![\w.+-])"
    r"(?P<value>\d+(?:\.\d+)?)"
    r"\s*"
    r"(?P<unit>"
    r"seconds?|secs?|"
    r"minutes?|mins?|"
    r"hours?|hrs?|"
    r"सेकंड|सेकण्ड|मिनट|घंटे|घंटा"
    r")"
    r"(?!\w)"
)


FILENAME_PATTERN = re.compile(
    r'(?:"(?P<quoted>[^"\r\n\\/]+\.[a-z0-9]{1,8})"'
    r"|(?P<plain>"
    r"(?<![\w./\\])"
    r"[\w-]+(?:\.[\w-]+)*"
    r"\.(?:pdf|txt|csv|xlsx?|docx?|pptx?|"
    r"py|cpp|c|h|json|yaml|yml|md|"
    r"png|jpe?g|zip|html|css|js)"
    r"(?![\w.])"
    r"))",
    re.IGNORECASE,
)


DURATION_MULTIPLIERS = {
    "second": 1,
    "seconds": 1,
    "sec": 1,
    "secs": 1,
    "सेकंड": 1,
    "सेकण्ड": 1,
    "minute": 60,
    "minutes": 60,
    "min": 60,
    "mins": 60,
    "मिनट": 60,
    "hour": 3600,
    "hours": 3600,
    "hr": 3600,
    "hrs": 3600,
    "घंटा": 3600,
    "घंटे": 3600,
}


def normalize_entity_text(text: str) -> str:
    return unicodedata.normalize(
        "NFKC", text
    ).casefold()


def is_word_character(character: str) -> bool:
    return (
        character.isalnum()
        or character == "_"
        or unicodedata.category(character).startswith("M")
    )


def has_valid_boundaries(
    text: str,
    start: int,
    end: int,
) -> bool:
    if start > 0 and is_word_character(text[start - 1]):
        return False

    if end < len(text) and is_word_character(text[end]):
        return False

    return True


class EntityExtractor:

    MAX_INPUT_LENGTH = 500
    MAX_DURATION_SECONDS = 86400

    def __init__(self) -> None:
        self._dictionary = self._build_dictionary()

    @staticmethod
    def _build_dictionary() -> tuple:
        entries = []

        categories = (
            (EntityType.APPLICATION, APPLICATION_ALIASES),
            (EntityType.SYSTEM_RESOURCE, RESOURCE_ALIASES),
            (EntityType.REFERENCE, REFERENCE_ALIASES),
        )

        for entity_type, mapping in categories:
            for canonical_value, aliases in mapping.items():
                for alias in aliases:
                    entries.append(
                        (
                            normalize_entity_text(alias),
                            entity_type,
                            canonical_value,
                        )
                    )

        # Longer aliases receive priority.
        entries.sort(
            key=lambda item: len(item[0]),
            reverse=True,
        )

        return tuple(entries)

    @staticmethod
    def _overlaps(
        start: int,
        end: int,
        entities: list[Entity],
    ) -> bool:
        return any(
            start < entity.end and end > entity.start
            for entity in entities
        )

    def _extract_dictionary(
        self,
        text: str,
        entities: list[Entity],
    ) -> None:

        for alias, entity_type, value in self._dictionary:

            for match in re.finditer(
                re.escape(alias), text
            ):
                start, end = match.span()

                if not has_valid_boundaries(
                    text, start, end
                ):
                    continue

                if self._overlaps(
                    start, end, entities
                ):
                    continue

                entities.append(
                    Entity(
                        type=entity_type,
                        value=value,
                        text=match.group(),
                        start=start,
                        end=end,
                    )
                )

    def _extract_percentages(
        self,
        text: str,
        entities: list[Entity],
    ) -> None:

        for match in PERCENTAGE_PATTERN.finditer(text):
            value = float(match.group("value"))

            if not 0 <= value <= 100:
                continue

            if value.is_integer():
                value = int(value)

            start, end = match.span()

            if self._overlaps(start, end, entities):
                continue

            entities.append(
                Entity(
                    type=EntityType.PERCENTAGE,
                    value=value,
                    text=match.group(),
                    start=start,
                    end=end,
                )
            )

    def _extract_durations(
        self,
        text: str,
        entities: list[Entity],
    ) -> None:

        for match in DURATION_PATTERN.finditer(text):
            value = float(match.group("value"))
            unit = match.group("unit")

            multiplier = DURATION_MULTIPLIERS.get(unit)

            if multiplier is None:
                continue

            seconds = value * multiplier

            if not 0 < seconds <= self.MAX_DURATION_SECONDS:
                continue

            if seconds.is_integer():
                seconds = int(seconds)

            start, end = match.span()

            if self._overlaps(start, end, entities):
                continue

            entities.append(
                Entity(
                    type=EntityType.DURATION,
                    value=seconds,
                    text=match.group(),
                    start=start,
                    end=end,
                )
            )

    def _extract_filenames(
        self,
        text: str,
        entities: list[Entity],
    ) -> None:

        for match in FILENAME_PATTERN.finditer(text):

            value = (
                match.group("quoted")
                or match.group("plain")
            )

            start, end = match.span()

            if self._overlaps(start, end, entities):
                continue

            entities.append(
                Entity(
                    type=EntityType.FILENAME,
                    value=value,
                    text=match.group(),
                    start=start,
                    end=end,
                )
            )

    def extract(self, text: str) -> tuple[Entity, ...]:

        if not isinstance(text, str):
            return ()

        if not text.strip():
            return ()

        if len(text) > self.MAX_INPUT_LENGTH:
            return ()

        normalized = normalize_entity_text(text)

        if len(normalized) > self.MAX_INPUT_LENGTH:
            return ()

        entities: list[Entity] = []

        # Structured entities receive priority over
        # dictionary matches inside filenames.
        self._extract_filenames(normalized, entities)
        self._extract_percentages(normalized, entities)
        self._extract_durations(normalized, entities)
        self._extract_dictionary(normalized, entities)

        entities.sort(key=lambda entity: entity.start)

        unique_entities = []
        seen = set()

        for entity in entities:
            key = (entity.type, entity.value)

            if key in seen:
                continue

            seen.add(key)
            unique_entities.append(entity)

        return tuple(unique_entities)
