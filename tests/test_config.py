import pytest

from aurix.config import Config, parse_bool
from aurix.core.exceptions import ConfigurationError


def test_default_config():

    config = Config()

    assert config.assistant_name == "AURIX"
    assert config.debug is False


def test_parse_true():

    for value in ["true", "1", "yes", "on", "TRUE"]:

        assert parse_bool(value) is True


def test_parse_false():

    for value in ["false", "0", "no", "off", "FALSE"]:

        assert parse_bool(value) is False


def test_invalid_boolean():

    with pytest.raises(ConfigurationError):

        parse_bool("invalid")


def test_invalid_environment():

    with pytest.raises(ConfigurationError):

        Config(environment="unknown")


def test_invalid_log_level():

    with pytest.raises(ConfigurationError):

        Config(log_level="INVALID")


def test_invalid_voice_gender():

    with pytest.raises(ConfigurationError):

        Config(voice_gender="invalid")


def test_production_debug_rejected():

    with pytest.raises(ConfigurationError):

        Config(
            environment="production",
            debug=True
        )


def test_api_key_hidden():

    config = Config(api_key="secret-test-key")

    assert "secret-test-key" not in repr(config)

    assert config.has_api_key is True


def test_environment_loading(monkeypatch):

    monkeypatch.setenv("AURIX_NAME", "TEST-AURIX")

    monkeypatch.setenv("AURIX_DEBUG", "true")

    monkeypatch.setenv("AURIX_ENV", "testing")

    config = Config.from_env()

    assert config.assistant_name == "TEST-AURIX"

    assert config.debug is True

    assert config.environment == "testing"