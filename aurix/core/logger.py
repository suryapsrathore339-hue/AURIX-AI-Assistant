import logging

from logging.handlers import RotatingFileHandler

from aurix.config import config


def setup_logging() -> logging.Logger:

    logger = logging.getLogger("aurix")

    logger.setLevel(config.log_level)

    logger.propagate = False

    if logger.handlers:
        return logger

    config.log_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    log_file = config.log_dir / "aurix.log"

    handler = RotatingFileHandler(
        filename=log_file,
        maxBytes=1024 * 1024,
        backupCount=3,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        fmt=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    handler.setFormatter(formatter)

    logger.addHandler(handler)

    return logger


def get_logger(name: str) -> logging.Logger:

    return logging.getLogger(f"aurix.{name}")