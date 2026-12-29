"""analyze_page node — detects form fields on the current page."""

from __future__ import annotations

from src.models.schemas import FormField
from src.utils.logger import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Skiplist for hidden / irrelevant field types
# ---------------------------------------------------------------------------
_SKIP_TYPES = {"hidden", "submit", "button", "reset", "image"}


def raw_elements_to_form_fields(elements: list[dict]) -> list[FormField]:
    """Convert raw browser-extracted element dicts to FormField objects.

    Skips hidden inputs and elements without a usable selector.

    Args:
        elements: List of dicts from ``get_form_elements``.

    Returns:
        List of structured ``FormField`` objects.
    """
    fields: list[FormField] = []
    for el in elements:
        selector = el.get("selector", "")
        field_type = el.get("type", "text")

        # Skip hidden/button elements and those without a selector
        if not selector or field_type in _SKIP_TYPES:
            continue

        fields.append(
            FormField(
                selector=selector,
                name=el.get("name", ""),
                field_type=field_type,
                label=el.get("label", ""),
                is_required=el.get("required", False),
                options=el.get("options", []),
            )
        )

    logger.info("Identified %d actionable form fields", len(fields))
    return fields


async def analyze_page_node(state: dict) -> dict:
    """LangGraph node: analyse the current page and detect form fields.

    Expects ``state["page_html"]`` to already contain the raw HTML
    (set by the browser navigation step) **or** will use Playwright
    live extraction when running end-to-end.

    Also detects navigation buttons (Next/Continue/Submit) and the
    ATS platform for multi-step form handling.
    """
    from src.tools.browser import (
        detect_navigation_buttons,
        detect_platform,
        get_browser,
        get_form_elements,
        get_navigation_buttons,
        get_page,
        navigate_to,
    )

    url = state.get("url", "")
    if not url:
        return {**state, "error_message": "No URL provided", "current_step": "error"}

    async with get_browser() as browser:
        async with get_page(browser) as page:
            await navigate_to(page, url)
            raw_elements = await get_form_elements(page)
            raw_buttons = await get_navigation_buttons(page)
            html = await page.content()

    fields = raw_elements_to_form_fields(raw_elements)
    navigation = detect_navigation_buttons(raw_buttons)
    platform = detect_platform(url=url, html=html)
    step_count = state.get("step_count", 0) + 1

    logger.info(
        "Page analysis complete — %d fields, platform=%s, has_next=%s, step=%d",
        len(fields),
        platform,
        navigation["has_next"],
        step_count,
    )

    return {
        **state,
        "detected_fields": [f.model_dump() for f in fields],
        "page_html": html,
        "current_step": "fields_detected",
        "navigation": navigation,
        "platform": platform,
        "step_count": step_count,
    }
