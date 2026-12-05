import logging
import pytest

from dataclasses import replace
from logging.handlers import RotatingFileHandler

import aurix.core.logger as logger_module


@pytest.fixture
def test_logger(tmp_path, monkeypatch):

    logger = logging.getLogger("aurix")

    original_handlers = logger.handlers[:]

    original_level = logger.level

    original_propagate = logger.propagate

    for handler in original_handlers:

        logger.removeHandler(handler)

    test_config = replace(
        logger_module.config,
        log_dir=tmp_path,
        log_level="INFO"
    )

    monkeypatch.setattr(
        logger_module,
        "config",
        test_config
    )

    try:

        logger = logger_module.setup_logging()

        yield logger, tmp_path

    finally:

        for handler in logger.handlers[:]:

            handler.close()

            logger.removeHandler(handler)

        for handler in original_handlers:

            logger.addHandler(handler)

        logger.setLevel(original_level)

        logger.propagate = original_propagate


def test_log_file_created(test_logger):

    logger, path = test_logger

    assert (path / "aurix.log").exists()


def test_log_message_written(test_logger):

    logger, path = test_logger

    logger.info("AURIX logging test")

    content = (path / "aurix.log").read_text(
        encoding="utf-8"
    )

    assert "AURIX logging test" in content


def test_debug_filtered(test_logger):

    logger, path = test_logger

    logger.debug("Hidden debug message")

    content = (path / "aurix.log").read_text(
        encoding="utf-8"
    )

    assert "Hidden debug message" not in content


def test_duplicate_handlers_prevented(test_logger):

    logger, path = test_logger

    count = len(logger.handlers)

    logger_module.setup_logging()

    assert len(logger.handlers) == count


def test_rotating_file_handler(test_logger):

    logger, path = test_logger

    handler = logger.handlers[0]

    assert isinstance(handler, RotatingFileHandler)

    assert handler.maxBytes == 1024 * 1024

    assert handler.backupCount == 3