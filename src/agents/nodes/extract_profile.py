"""Extract and merge user profile from config.py and PDF resume."""

from __future__ import annotations

import glob
from pathlib import Path

from src.models.schemas import UserProfile
from src.tools.resume import extract_text_from_pdf, generate_summary_with_llm, load_config_profile
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Glob patterns to locate a PDF resume in the project tree
_RESUME_GLOBS = [
    "profile-*/**/*.pdf",
    "resume*.pdf",
    "*.pdf",
]


def _find_resume_pdf() -> Path | None:
    """Search common locations for a PDF resume."""
    for pattern in _RESUME_GLOBS:
        matches = sorted(glob.glob(pattern, recursive=True))
        if matches:
            logger.debug("Found resume PDF via pattern '%s': %s", pattern, matches[0])
            return Path(matches[0])
    return None


def _build_summary_from_pdf(pdf_text: str) -> str:
    """Create a concise professional summary from raw PDF text.

    Uses a simple heuristic: take the first ~500 characters of meaningful
    text as a summary.  The LLM-based summary (T022) will replace this
    with a richer version later.
    """
    lines = [ln.strip() for ln in pdf_text.splitlines() if ln.strip()]
    # Skip very short header lines, collect until ~500 chars
    summary_parts: list[str] = []
    char_count = 0
    for line in lines:
        if len(line) < 3:
            continue
        summary_parts.append(line)
        char_count += len(line)
        if char_count >= 500:
            break
    return " ".join(summary_parts)


def _merge_pdf_into_profile(profile: UserProfile, pdf_text: str) -> UserProfile:
    """Enrich a UserProfile with data extracted from PDF resume text.

    Adds a professional summary (LLM-generated when available, heuristic
    fallback) and parses experience entries from the PDF.
    """
    if not profile.summary:
        # Try LLM-based summary first (T022)
        llm_summary = generate_summary_with_llm(pdf_text, profile)
        if llm_summary:
            profile.summary = llm_summary
            logger.info("Using LLM-generated summary (%d chars)", len(llm_summary))
        else:
            # Heuristic fallback
            summary = _build_summary_from_pdf(pdf_text)
            if summary:
                profile.summary = summary
                logger.info("Using heuristic summary (%d chars)", len(summary))

    # --- T023: experience structuring ---
    # Parse experience blocks from PDF text using keyword markers
    _extract_experience_from_pdf(profile, pdf_text)

    return profile


def _extract_experience_from_pdf(profile: UserProfile, pdf_text: str) -> None:
    """Parse simple experience entries from PDF text.

    Looks for common section headers and extracts company/role pairs.
    This is a heuristic approach; the LLM-based version (T022) will
    provide more accurate extraction.
    """
    if profile.experience:
        # Already has experience from config.py — don't overwrite
        return

    from src.models.schemas import ExperienceItem

    lines = pdf_text.splitlines()
    in_experience_section = False
    experience_items: list[ExperienceItem] = []

    for line in lines:
        stripped = line.strip()
        lower = stripped.lower()

        # Detect experience section headers
        if any(
            kw in lower
            for kw in ["experience", "work history", "employment", "professional background"]
        ):
            in_experience_section = True
            continue

        # Detect end of experience section
        if in_experience_section and any(
            kw in lower
            for kw in ["education", "skills", "certifications", "projects", "publications"]
        ):
            in_experience_section = False
            continue

        # Simple heuristic: lines with " at " or " - " may be role/company
        if in_experience_section and stripped and len(stripped) > 5:
            if " at " in stripped.lower():
                parts = stripped.split(" at ", 1)
                if len(parts) == 2:
                    experience_items.append(
                        ExperienceItem(
                            role=parts[0].strip(),
                            company=parts[1].strip(),
                            start_date="",
                            end_date="",
                        )
                    )

    if experience_items:
        profile.experience = experience_items
        logger.info("Extracted %d experience items from PDF", len(experience_items))


def extract_profile_node(state: dict) -> dict:
    """LangGraph node: load user profile from config.py and optionally enrich with PDF.

    Returns a state update dict with ``user_profile`` (serialized) and
    ``current_step`` set to ``"profile_extracted"``.
    """
    logger.info("Extracting user profile …")

    # 1. Load structured data from config.py
    profile = load_config_profile("config.py")

    # 2. Optionally enrich with PDF resume
    resume_path = _find_resume_pdf()
    if resume_path is not None:
        try:
            pdf_text = extract_text_from_pdf(resume_path)
            profile = _merge_pdf_into_profile(profile, pdf_text)
        except Exception:
            logger.warning("Failed to process resume PDF — continuing with config only", exc_info=True)
    else:
        logger.info("No PDF resume found — using config.py data only")

    logger.info(
        "Profile ready: %s %s, %d skills, %d experience items",
        profile.first_name,
        profile.last_name,
        len(profile.skills),
        len(profile.experience),
    )

    return {
        "user_profile": profile.model_dump(),
        "current_step": "profile_extracted",
    }
