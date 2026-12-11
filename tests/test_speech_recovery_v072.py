import pytest
from aurix.speech.recovery import recover_command

@pytest.mark.parametrize("text, expected", [
    ("XP CPU usage", "cpu"), ("RAM usage", "ram"),
    ("Show battery status", "battery"), ("Pro system information", "system status"),
    ("How much storage is available", "disk"), ("Next CPU usage", "cpu"),
    ("What is the current time", "time"), ("How much storage available", "disk"),
    ("Tell me the processor usage", "cpu"), ("Show available memory", "ram"),
    ("How much battery is remaining", "battery"), ("Check disk space", "disk"),
    ("Display system information", "system status"), ("Tell me the time", "time"),
    ("What is today's date", "date"),
    ("Please don't check CPU usage", None), ("My CPU is expensive", None),
    ("Check RAM and CPU", None), ("Delete disk files", None),
    ("Show me how to replace the battery", None), ("Show battery status tomorrow", None),
    ("Experience", None), ("", None), (None, None),
])
def test_recovery(text, expected):
    assert recover_command(text) == expected
