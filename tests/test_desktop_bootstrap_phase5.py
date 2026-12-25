from dataclasses import replace
from unittest.mock import patch

from aurix.config import config
from aurix.desktop.factory import create_assistant


def test_desktop_bootstrap_handlers():
    cfg = replace(config, memory_enabled=False, filesystem_roots_json="{}")
    with patch("aurix.config.config", cfg):
        assistant = create_assistant(lambda request: False)
    assert assistant.filesystem is not None
    assert assistant.system_control is not None
    assert assistant.device_intelligence is not None
    assert assistant.memory is not None
    assert not assistant.personalization.enabled


def test_desktop_bootstrap_personalization(tmp_path):
    cfg = replace(config, memory_enabled=True, personalization_enabled=True,
                  personal_context_enabled=True, filesystem_roots_json="{}")
    with patch("aurix.config.config", cfg), patch("pathlib.Path.home", return_value=tmp_path):
        assistant = create_assistant(lambda request: False)
    assert assistant.personalization.enabled
    assert assistant.personalization.context is not None


def test_desktop_bootstrap_without_authorization():
    assistant = create_assistant()
    assert assistant.filesystem is None
    assert assistant.system_control is None
    assert assistant.device_intelligence is None
