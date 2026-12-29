"""map_fields node — maps user profile data to detected form fields."""

from __future__ import annotations

import json

from langchain_core.messages import HumanMessage, SystemMessage

from src.models.schemas import FormField, UserProfile
from src.utils.llm import get_llm
from src.utils.logger import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Deterministic mapping (no LLM needed for standard fields)
# ---------------------------------------------------------------------------
_FIELD_KEYWORDS: dict[str, str] = {
    # label keyword -> UserProfile attribute
    "first name": "first_name",
    "first_name": "first_name",
    "fname": "first_name",
    "last name": "last_name",
    "last_name": "last_name",
    "lname": "last_name",
    "surname": "last_name",
    "email": "email",
    "e-mail": "email",
    "phone": "phone",
    "telephone": "phone",
    "mobile": "phone",
    "cell": "phone",
    "linkedin": "linkedin_url",
    "github": "github_url",
    "address": "address",
    "location": "address",
    "city": "address",
    "years of experience": "total_years_of_experience",
    "years experience": "total_years_of_experience",
    "experience years": "total_years_of_experience",
    "total experience": "total_years_of_experience",
    "summary": "summary",
    "about me": "summary",
    "about": "summary",
    "cover letter": "summary",
}


def _match_keyword(label: str, name: str) -> str | None:
    """Return the UserProfile attribute name if the field matches a keyword."""
    combined = f"{label} {name}".lower()
    for keyword, attr in _FIELD_KEYWORDS.items():
        if keyword in combined:
            return attr
    return None


def map_profile_to_fields(
    profile: UserProfile,
    fields: list[FormField],
) -> list[FormField]:
    """Map user profile values to form fields using keyword matching.

    This is the fast, deterministic path. For ambiguous fields the LLM
    mapper (``map_fields_with_llm``) can be used as a fallback.

    Args:
        profile: The user's profile data.
        fields: Detected form fields.

    Returns:
        A new list of FormField with ``value`` populated where possible.
    """
    profile_dict = profile.model_dump()
    filled: list[FormField] = []

    for field in fields:
        new_field = field.model_copy()
        attr = _match_keyword(field.label, field.name)
        if attr and attr in profile_dict:
            value = profile_dict[attr]
            if isinstance(value, list):
                value = ", ".join(str(v) for v in value)
            new_field.value = str(value)
            logger.info(
                "Mapped field '%s' -> profile.%s = '%s'",
                field.label or field.name,
                attr,
                new_field.value[:50],
            )
        filled.append(new_field)

    mapped_count = sum(1 for f in filled if f.value)
    logger.info("Deterministic mapping: %d/%d fields filled", mapped_count, len(fields))
    return filled


async def map_fields_with_llm(
    profile: UserProfile,
    fields: list[FormField],
) -> list[FormField]:
    """Use the LLM to map ambiguous fields that keyword matching missed.

    Args:
        profile: The user's profile data.
        fields: Form fields (some may already have values from keyword mapping).

    Returns:
        Updated list of FormField with additional values from LLM.
    """
    unmapped = [f for f in fields if not f.value and f.field_type != "file"]
    if not unmapped:
        logger.info("No unmapped fields — skipping LLM mapping")
        return fields

    llm = get_llm()

    profile_json = json.dumps(
        {
            k: v
            for k, v in profile.model_dump().items()
            if v and k not in ("experience", "education")
        },
        indent=2,
    )
    fields_json = json.dumps(
        [{"selector": f.selector, "label": f.label, "type": f.field_type} for f in unmapped],
        indent=2,
    )

    messages = [
        SystemMessage(
            content=(
                "You are a form-filling assistant. Given a user profile and a list of "
                "form fields, return a JSON array of objects with 'selector' and 'value' "
                "keys. Only include fields you can confidently fill. Do NOT guess."
            )
        ),
        HumanMessage(
            content=(
                f"User Profile:\n{profile_json}\n\n"
                f"Unmapped Form Fields:\n{fields_json}\n\n"
                "Return ONLY valid JSON array."
            )
        ),
    ]

    response = await llm.ainvoke(messages)
    try:
        mappings = json.loads(response.content)
    except (json.JSONDecodeError, TypeError):
        logger.warning("LLM returned invalid JSON for field mapping: %s", response.content[:200])
        return fields

    # Apply LLM mappings
    mapping_dict = {m["selector"]: m["value"] for m in mappings if "selector" in m and "value" in m}

    result: list[FormField] = []
    for field in fields:
        new_field = field.model_copy()
        if not new_field.value and new_field.selector in mapping_dict:
            new_field.value = str(mapping_dict[new_field.selector])
            logger.info(
                "LLM mapped field '%s' -> '%s'",
                new_field.label or new_field.selector,
                new_field.value[:50],
            )
        result.append(new_field)

    return result


async def map_fields_node(state: dict) -> dict:
    """LangGraph node: map profile data to detected fields."""
    profile_data = state.get("user_profile", {})
    if not profile_data:
        return {**state, "error_message": "No user profile loaded", "current_step": "error"}

    profile = UserProfile(**profile_data) if isinstance(profile_data, dict) else profile_data

    raw_fields = state.get("detected_fields", [])
    fields = [
        FormField(**f) if isinstance(f, dict) else f
        for f in raw_fields
    ]

    # Stage 1: deterministic keyword matching
    filled = map_profile_to_fields(profile, fields)

    # Stage 2: LLM for remaining unmapped fields
    filled = await map_fields_with_llm(profile, filled)

    return {
        **state,
        "filled_fields": [f.model_dump() for f in filled],
        "current_step": "fields_mapped",
    }
