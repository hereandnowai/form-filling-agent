"""Resume and config.py parsing utilities."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from pypdf import PdfReader

from src.models.schemas import ExperienceItem, UserProfile
from src.utils.logger import get_logger

logger = get_logger(__name__)


def extract_text_from_pdf(pdf_path: str | Path) -> str:
    """Extract raw text from a PDF file.

    Args:
        pdf_path: Path to the PDF resume file.

    Returns:
        Concatenated text from all pages.
    """
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"Resume PDF not found: {pdf_path}")

    reader = PdfReader(str(pdf_path))
    pages_text: list[str] = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        pages_text.append(text)
        logger.debug("Extracted %d chars from page %d", len(text), i + 1)

    full_text = "\n".join(pages_text)
    logger.info(
        "Extracted %d characters from %d pages of %s",
        len(full_text),
        len(reader.pages),
        pdf_path.name,
    )
    return full_text


def load_config_profile(config_path: str | Path) -> UserProfile:
    """Load user profile data from a config.py file.

    Args:
        config_path: Path to the config.py file.

    Returns:
        A UserProfile populated from the config module's variables.
    """
    config_path = Path(config_path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    # Dynamically load the config module
    spec = importlib.util.spec_from_file_location("user_config", str(config_path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load config from {config_path}")

    module = importlib.util.module_from_spec(spec)
    sys.modules["user_config"] = module
    spec.loader.exec_module(module)

    # Build experience list
    raw_experience = getattr(module, "EXPERIENCE", [])
    experience_items: list[ExperienceItem] = []
    for exp in raw_experience:
        if isinstance(exp, dict):
            experience_items.append(ExperienceItem(**exp))

    profile = UserProfile(
        first_name=getattr(module, "FIRST_NAME", ""),
        last_name=getattr(module, "LAST_NAME", ""),
        email=getattr(module, "EMAIL", ""),
        phone=getattr(module, "PHONE", ""),
        address=getattr(module, "ADDRESS", ""),
        linkedin_url=getattr(module, "LINKEDIN", ""),
        github_url=getattr(module, "GITHUB", ""),
        skills=getattr(module, "SKILLS", []),
        experience=experience_items,
        total_years_of_experience=getattr(
            module, "Total_Relevant_Years_of_Experience", 0
        ),
    )

    logger.info(
        "Loaded profile for %s %s with %d skills",
        profile.first_name,
        profile.last_name,
        len(profile.skills),
    )
    return profile


def generate_summary_with_llm(pdf_text: str, profile: UserProfile) -> str:
    """Generate a professional summary using the LLM.

    Combines PDF resume text with structured profile data to produce a
    concise "About me" paragraph suitable for job application forms.

    Args:
        pdf_text: Raw text extracted from the resume PDF.
        profile: Structured user profile from config.py.

    Returns:
        A 2-3 sentence professional summary string.
    """
    from langchain_core.messages import HumanMessage, SystemMessage

    from src.utils.llm import get_llm

    llm = get_llm()

    skills_str = ", ".join(profile.skills[:10]) if profile.skills else "various technologies"

    messages = [
        SystemMessage(
            content=(
                "You are a professional resume writer. Write a concise 2-3 sentence "
                "professional summary for a job application 'About me' field. "
                "Use third person. Be factual. Do not invent details."
            ),
        ),
        HumanMessage(
            content=(
                f"Name: {profile.first_name} {profile.last_name}\n"
                f"Years of experience: {profile.total_years_of_experience}\n"
                f"Key skills: {skills_str}\n\n"
                f"Resume excerpt:\n{pdf_text[:1200]}"
            ),
        ),
    ]

    try:
        response = llm.invoke(messages)
        summary = response.content.strip()
        logger.info("LLM generated summary (%d chars)", len(summary))
        return summary
    except Exception:
        logger.warning("LLM summary generation failed — falling back to heuristic", exc_info=True)
        return ""
