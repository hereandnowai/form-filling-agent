"""Pydantic models for the form-filling agent."""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import BaseModel, Field


class ExperienceItem(BaseModel):
    """A single work experience entry."""

    company: str
    role: str
    start_date: str
    end_date: str = "Present"
    description: str = ""


class EducationItem(BaseModel):
    """A single education entry."""

    institution: str
    degree: str
    field_of_study: str = ""
    start_date: str = ""
    end_date: str = ""


class UserProfile(BaseModel):
    """Consolidated applicant profile data."""

    first_name: str
    last_name: str
    email: str
    phone: str
    address: str = ""
    linkedin_url: str = ""
    github_url: str = ""
    skills: list[str] = Field(default_factory=list)
    experience: list[ExperienceItem] = Field(default_factory=list)
    education: list[EducationItem] = Field(default_factory=list)
    total_years_of_experience: int = 0
    summary: str = ""


class FormField(BaseModel):
    """Representation of an HTML form input field."""

    selector: str = ""
    name: str = ""
    field_type: str = "text"  # text, email, file, select, radio, textarea, checkbox
    label: str = ""
    is_required: bool = False
    options: list[str] = Field(default_factory=list)  # For select/radio fields
    value: str = ""  # Assigned by agent


def _merge_fields(
    left: list[FormField], right: list[FormField]
) -> list[FormField]:
    """Merge two lists of FormField, right overrides left by selector."""
    merged = {f.selector: f for f in left}
    for f in right:
        merged[f.selector] = f
    return list(merged.values())


class ApplicationState(BaseModel):
    """LangGraph state tracking a single job application."""

    url: str = ""
    user_profile: Optional[UserProfile] = None
    current_step: str = "init"
    page_html: str = ""
    detected_fields: Annotated[list[FormField], _merge_fields] = Field(
        default_factory=list
    )
    filled_fields: list[FormField] = Field(default_factory=list)
    submission_status: str = "pending"  # pending, filled, submitted, error
    error_message: str = ""
    screenshots: list[str] = Field(default_factory=list)
    requires_confirmation: bool = True
