"""
Central Logging Utility for Project Orbis
Path: /Users/prakhar/Desktop/project_orbis/backend/utils/logger.py
"""

import sys
import logging

LOG_FORMAT = "%(asctime)s [%(levelname)s] [%(name)s] %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

def setup_logger(name: str = "Orbis", level: int = logging.INFO) -> logging.Logger:
    """Configures and returns a logger instance with uniform formatting."""
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if not logger.handlers:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    return logger

def get_logger(name: str) -> logging.Logger:
    """Get a named logger with Orbis standard configuration."""
    return setup_logger(name)
