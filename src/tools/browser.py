"""Playwright browser utilities for page interaction."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from playwright.async_api import Browser, BrowserContext, Page, async_playwright

from src.utils.config import HEADLESS
from src.utils.logger import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def get_browser() -> AsyncGenerator[Browser, None]:
    """Launch and yield a Playwright Chromium browser instance."""
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=HEADLESS)
        logger.info("Browser launched (headless=%s)", HEADLESS)
        try:
            yield browser
        finally:
            await browser.close()
            logger.info("Browser closed")


@asynccontextmanager
async def get_page(browser: Browser) -> AsyncGenerator[Page, None]:
    """Create and yield a new browser page with a fresh context."""
    context: BrowserContext = await browser.new_context(
        viewport={"width": 1280, "height": 720},
        user_agent=(
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
    )
    page = await context.new_page()
    try:
        yield page
    finally:
        await context.close()


async def navigate_to(page: Page, url: str, timeout: int = 30_000) -> None:
    """Navigate to a URL and wait for the page to be ready."""
    logger.info("Navigating to %s", url)
    await page.goto(url, wait_until="domcontentloaded", timeout=timeout)
    await page.wait_for_load_state("networkidle", timeout=timeout)


async def take_screenshot(page: Page, path: str) -> str:
    """Take a screenshot and return the file path."""
    await page.screenshot(path=path, full_page=True)
    logger.info("Screenshot saved to %s", path)
    return path


async def extract_page_html(page: Page) -> str:
    """Extract the full HTML content of the current page."""
    return await page.content()


async def get_form_elements(page: Page) -> list[dict]:
    """Extract all visible form input elements from the page.

    Returns a list of dicts with keys: selector, name, type, label, required, options.
    """
    elements = await page.evaluate("""
        () => {
            const fields = [];
            const inputs = document.querySelectorAll(
                'input, select, textarea'
            );
            for (const el of inputs) {
                if (el.offsetParent === null) continue;  // Skip hidden elements

                let label = '';
                // Try <label for="id">
                if (el.id) {
                    const labelEl = document.querySelector(`label[for="${el.id}"]`);
                    if (labelEl) label = labelEl.innerText.trim();
                }
                // Fallback: closest label ancestor
                if (!label) {
                    const parent = el.closest('label');
                    if (parent) label = parent.innerText.trim();
                }
                // Fallback: aria-label or placeholder
                if (!label) {
                    label = el.getAttribute('aria-label')
                         || el.getAttribute('placeholder')
                         || el.getAttribute('name')
                         || '';
                }

                let options = [];
                if (el.tagName === 'SELECT') {
                    options = Array.from(el.options).map(o => o.text.trim());
                }

                const selector = el.id
                    ? `#${el.id}`
                    : el.name
                    ? `[name="${el.name}"]`
                    : '';

                fields.push({
                    selector: selector,
                    name: el.name || '',
                    type: el.type || el.tagName.toLowerCase(),
                    label: label,
                    required: el.required || false,
                    options: options,
                });
            }
            return fields;
        }
    """)
    logger.info("Detected %d form elements on page", len(elements))
    return elements


# ---------------------------------------------------------------------------
# Navigation button detection
# ---------------------------------------------------------------------------

_NEXT_KEYWORDS = {"next", "continue", "proceed", "next step", "forward"}
_SUBMIT_KEYWORDS = {"submit", "submit application", "apply", "apply now", "send", "finish"}
_BACK_KEYWORDS = {"back", "previous", "prev", "go back"}


def detect_navigation_buttons(buttons: list[dict]) -> dict:
    """Classify a list of button-like elements into navigation categories.

    Args:
        buttons: List of dicts with ``text``, ``type``, and ``selector`` keys.

    Returns:
        Dict with ``has_next``, ``has_submit``, ``has_previous`` booleans and
        corresponding ``*_selector`` strings.
    """
    result: dict = {
        "has_next": False,
        "next_selector": "",
        "has_submit": False,
        "submit_selector": "",
        "has_previous": False,
        "previous_selector": "",
    }

    for btn in buttons:
        text = btn.get("text", "").strip().lower()
        selector = btn.get("selector", "")

        if any(kw in text for kw in _NEXT_KEYWORDS) and not result["has_next"]:
            result["has_next"] = True
            result["next_selector"] = selector
        elif any(kw in text for kw in _SUBMIT_KEYWORDS) and not result["has_submit"]:
            result["has_submit"] = True
            result["submit_selector"] = selector
        elif any(kw in text for kw in _BACK_KEYWORDS) and not result["has_previous"]:
            result["has_previous"] = True
            result["previous_selector"] = selector

    return result


async def get_navigation_buttons(page: "Page") -> list[dict]:
    """Extract clickable button / submit elements from the page.

    Returns a list of dicts with ``text``, ``type``, and ``selector`` keys.
    """
    buttons = await page.evaluate("""
        () => {
            const results = [];
            const els = document.querySelectorAll(
                'button, input[type="submit"], a[role="button"], [class*="btn"]'
            );
            for (const el of els) {
                if (el.offsetParent === null) continue;
                const text = (el.innerText || el.value || '').trim();
                if (!text) continue;
                const selector = el.id
                    ? `#${el.id}`
                    : el.name
                    ? `[name="${el.name}"]`
                    : '';
                results.push({
                    text: text,
                    type: el.type || el.tagName.toLowerCase(),
                    selector: selector,
                });
            }
            return results;
        }
    """)
    logger.info("Found %d button elements", len(buttons))
    return buttons


# ---------------------------------------------------------------------------
# Platform / ATS detection
# ---------------------------------------------------------------------------

_PLATFORM_URL_PATTERNS: list[tuple[str, str]] = [
    ("greenhouse.io", "greenhouse"),
    ("lever.co", "lever"),
    ("myworkdayjobs.com", "workday"),
    ("workday.com", "workday"),
    ("icims.com", "icims"),
    ("smartrecruiters.com", "smartrecruiters"),
    ("jobvite.com", "jobvite"),
    ("ashbyhq.com", "ashby"),
]

_PLATFORM_HTML_MARKERS: list[tuple[str, str]] = [
    ("greenhouse", "greenhouse"),
    ("lever-jobs-container", "lever"),
    ("workday", "workday"),
]


def detect_platform(url: str = "", html: str = "") -> str:
    """Detect the ATS platform from the URL and/or page HTML.

    Args:
        url: The job application page URL.
        html: Optional page HTML for fallback detection.

    Returns:
        Platform identifier string (e.g. ``"greenhouse"``, ``"lever"``,
        ``"generic"``).
    """
    url_lower = url.lower()
    for pattern, platform in _PLATFORM_URL_PATTERNS:
        if pattern in url_lower:
            logger.info("Detected platform '%s' from URL", platform)
            return platform

    html_lower = html.lower()
    for marker, platform in _PLATFORM_HTML_MARKERS:
        if marker in html_lower:
            logger.info("Detected platform '%s' from HTML", platform)
            return platform

    return "generic"
