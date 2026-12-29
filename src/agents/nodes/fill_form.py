"""fill_form node — types values into form fields via Playwright."""

from __future__ import annotations

from src.models.schemas import FormField
from src.utils.logger import get_logger

logger = get_logger(__name__)


async def fill_form_on_page(page, fields: list[FormField]) -> list[FormField]:
    """Fill form fields on a live Playwright page.

    Args:
        page: A Playwright Page instance.
        fields: List of FormField objects with values to fill.

    Returns:
        The same list of fields (unchanged; side-effects are on the page).
    """
    for field in fields:
        if not field.value or not field.selector:
            continue

        try:
            if field.field_type == "file":
                await page.set_input_files(field.selector, field.value)
                logger.info("Uploaded file '%s' to %s", field.value, field.selector)

            elif field.field_type in ("select-one", "select"):
                await page.select_option(field.selector, label=field.value)
                logger.info("Selected '%s' in %s", field.value, field.selector)

            elif field.field_type in ("radio", "checkbox"):
                await page.check(field.selector)
                logger.info("Checked %s", field.selector)

            else:
                # text, email, tel, url, textarea, etc.
                await page.fill(field.selector, field.value)
                logger.info(
                    "Filled %s with '%s'",
                    field.selector,
                    field.value[:40],
                )

        except Exception as exc:
            logger.error(
                "Failed to fill %s (%s): %s",
                field.selector,
                field.field_type,
                exc,
            )

    return fields


async def fill_form_node(state: dict) -> dict:
    """LangGraph node: fill the form on the live page.

    NOTE: In the full pipeline the page object is passed through context.
    For now this node logs what *would* be filled.
    """
    filled_fields_raw = state.get("filled_fields", [])
    fields = [
        FormField(**f) if isinstance(f, dict) else f
        for f in filled_fields_raw
    ]

    filled_count = sum(1 for f in fields if f.value)
    logger.info(
        "fill_form_node: %d/%d fields have values ready to fill",
        filled_count,
        len(fields),
    )

    return {
        **state,
        "current_step": "form_filled",
        "submission_status": "filled",
    }
