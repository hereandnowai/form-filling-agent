"""validate_submission node — verifies the application was submitted successfully."""

from __future__ import annotations

from src.utils.logger import get_logger

logger = get_logger(__name__)

# Keywords commonly found on success / confirmation pages
_SUCCESS_KEYWORDS = [
    "application submitted",
    "thank you for applying",
    "application received",
    "successfully submitted",
    "we received your application",
    "thanks for your interest",
    "application complete",
    "confirmation",
]

_ERROR_KEYWORDS = [
    "error",
    "something went wrong",
    "please try again",
    "required field",
    "invalid",
]


def check_submission_success(page_html: str) -> tuple[bool, str]:
    """Analyse page HTML to determine if the submission succeeded.

    Args:
        page_html: HTML content of the page after form submission.

    Returns:
        Tuple of (is_success, reason_message).
    """
    html_lower = page_html.lower()

    for keyword in _SUCCESS_KEYWORDS:
        if keyword in html_lower:
            return True, f"Success indicator found: '{keyword}'"

    for keyword in _ERROR_KEYWORDS:
        if keyword in html_lower:
            return False, f"Error indicator found: '{keyword}'"

    return False, "No clear success or error indicators found on page"


def validate_submission_node(state: dict) -> dict:
    """LangGraph node: verify whether the job application was submitted.

    Checks the current page HTML for success/error indicators and
    updates ``submission_status`` accordingly.
    """
    page_html = state.get("page_html", "")
    filled_count = len([f for f in state.get("filled_fields", []) if f.get("value")])

    if not page_html:
        logger.warning("No page HTML available for submission validation")
        return {
            **state,
            "submission_status": "filled",
            "current_step": "submission_validated",
        }

    is_success, reason = check_submission_success(page_html)

    if is_success:
        logger.info("Submission validated: %s (filled %d fields)", reason, filled_count)
        return {
            **state,
            "submission_status": "submitted",
            "current_step": "submission_validated",
        }

    logger.warning("Submission not confirmed: %s", reason)
    return {
        **state,
        "submission_status": "filled",
        "current_step": "submission_validated",
        "error_message": reason,
    }
