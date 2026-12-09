
"""
Smart City Traffic Intelligence Capstone
Part 2 - Python Data Analytics

Module: logging_config.py
Purpose: Centralised application logging configuration.
"""

import logging
import sys
from pathlib import Path


logger = logging.getLogger(__name__)


def configure_logging(
    log_file: str | Path,
    level: str = "INFO"
) -> None:
    """
    Configure application logging to the console and a log file.

    This function should only be called by an application
    entry point.
    """

    numeric_level = getattr(logging, level.upper(), None)

    if not isinstance(numeric_level, int):
        raise ValueError(f"Invalid logging level: {level}")

    log_path = Path(log_file)

    # Create the log directory if it does not exist.
    log_path.parent.mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter(
        fmt=(
            "%(asctime)s | "
            "%(levelname)-8s | "
            "%(name)s | "
            "%(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console output.
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)

    # Persistent file output.
    file_handler = logging.FileHandler(
        filename=log_path,
        mode="a",
        encoding="utf-8"
    )
    file_handler.setLevel(numeric_level)
    file_handler.setFormatter(formatter)

    # Configure handlers centrally at the application level.
    logging.basicConfig(
        level=numeric_level,
        handlers=[
            console_handler,
            file_handler
        ],
        force=True
    )

    logger.info(
        "Logging configured successfully. Level=%s, File=%s",
        level.upper(),
        log_path
    )
