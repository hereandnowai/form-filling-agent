"""validate node — validates filled fields before submission."""

from __future__ import annotations

from src.models.schemas import FormField
from src.utils.logger import get_logger

logger = get_logger(__name__)


def validate_fields(fields: list[FormField]) -> list[str]:
    """Validate that all required fields have values.

    Args:
        fields: List of FormField objects (some with values filled).

    Returns:
        List of error messages. Empty list means validation passed.
    """
    errors: list[str] = []
    for field in fields:
        if field.is_required and not field.value:
            label = field.label or field.name or field.selector
            errors.append(f"Required field '{label}' is empty")
            logger.warning("Validation failed: required field '%s' has no value", label)

    if not errors:
        logger.info("All %d fields passed validation", len(fields))
    else:
        logger.warning("%d validation error(s) found", len(errors))

    return errors


async def validate_node(state: dict) -> dict:
    """LangGraph node: validate filled fields before submission."""
    filled_fields_raw = state.get("filled_fields", [])
    fields = [
        FormField(**f) if isinstance(f, dict) else f
        for f in filled_fields_raw
    ]

    errors = validate_fields(fields)

    if errors:
        return {
            **state,
            "current_step": "validation_failed",
            "submission_status": "error",
            "error_message": "; ".join(errors),
        }

    return {
        **state,
        "current_step": "validated",
        "submission_status": "filled",
    }
