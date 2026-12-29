"""Logging utilities for the form-filling agent."""

from __future__ import annotations

import logging
import os
import sys
from datetime import datetime
from pathlib import Path

from src.utils.config import LOG_LEVEL

SCREENSHOTS_DIR = Path("screenshots")


def get_logger(name: str) -> logging.Logger:
    """Create a configured logger instance."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(name)-25s | %(levelname)-7s | %(message)s",
                datefmt="%H:%M:%S",
            )
        )
        logger.addHandler(handler)
    logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))
    return logger


async def capture_screenshot_on_failure(page, context: str = "error") -> str | None:
    """Take a screenshot when an error occurs during browser interaction.

    Args:
        page: Playwright Page object.
        context: A short label describing the failure context.

    Returns:
        Path to the saved screenshot, or None if capture failed.
    """
    logger = get_logger("screenshot")
    try:
        SCREENSHOTS_DIR.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = SCREENSHOTS_DIR / f"{context}_{timestamp}.png"
        await page.screenshot(path=str(filename), full_page=True)
        logger.info("Failure screenshot saved: %s", filename)
        return str(filename)
    except Exception:
        logger.warning("Failed to capture screenshot", exc_info=True)
        return None
