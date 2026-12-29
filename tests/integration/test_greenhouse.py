"""Integration tests for multi-step (Greenhouse-like) application flow."""

from __future__ import annotations

import pytest

from src.models.schemas import FormField, UserProfile
from src.tools.browser import detect_navigation_buttons, detect_platform
from src.agents.nodes.map_fields import map_profile_to_fields
from src.agents.nodes.validate import validate_fields


@pytest.fixture
def sample_profile() -> UserProfile:
    return UserProfile(
        first_name="Ruthran",
        last_name="RAGHAVAN",
        email="ruthran@hereandnow.co.in",
        phone="+91 8939561000",
        address="Chennai",
        linkedin_url="https://www.linkedin.com/in/ruthranraghavan",
        github_url="https://github.com/hereandnowai",
        skills=["Python", "Django", "React"],
        total_years_of_experience=10,
        summary="Experienced AI professional.",
    )


class TestMultiStepFlow:
    """Simulate a multi-step form: page-1 (personal info) → page-2 (experience)."""

    def test_step1_personal_info_mapping(self, sample_profile: UserProfile):
        """Step 1 fields (name, email, phone) should map correctly."""
        step1_fields = [
            FormField(selector="#first_name", label="First Name", field_type="text", is_required=True),
            FormField(selector="#last_name", label="Last Name", field_type="text", is_required=True),
            FormField(selector="#email", label="Email Address", field_type="email", is_required=True),
        ]
        mapped = map_profile_to_fields(sample_profile, step1_fields)
        values = {f.selector: f.value for f in mapped}
        assert values["#first_name"] == "Ruthran"
        assert values["#last_name"] == "RAGHAVAN"
        assert values["#email"] == "ruthran@hereandnow.co.in"

    def test_step2_experience_fields_mapping(self, sample_profile: UserProfile):
        """Step 2 fields (years of experience, linkedin) should map correctly."""
        step2_fields = [
            FormField(selector="#years_exp", label="Years of Experience", field_type="text"),
            FormField(selector="#linkedin", label="LinkedIn Profile", field_type="text"),
        ]
        mapped = map_profile_to_fields(sample_profile, step2_fields)
        values = {f.selector: f.value for f in mapped}
        assert values["#years_exp"] == "10"
        assert values["#linkedin"] == "https://www.linkedin.com/in/ruthranraghavan"

    def test_navigation_flow_step1_has_next(self):
        """Step 1 page should detect a 'Next' button, not a 'Submit'."""
        buttons = [
            {"text": "Next", "type": "button", "selector": "#next-step"},
        ]
        nav = detect_navigation_buttons(buttons)
        assert nav["has_next"] is True
        assert nav["has_submit"] is False

    def test_navigation_flow_step2_has_submit(self):
        """Final step page should detect a 'Submit' button."""
        buttons = [
            {"text": "Back", "type": "button", "selector": "#back"},
            {"text": "Submit Application", "type": "submit", "selector": "#submit"},
        ]
        nav = detect_navigation_buttons(buttons)
        assert nav["has_submit"] is True
        assert nav["has_previous"] is True
        assert nav["has_next"] is False

    def test_platform_detection_from_greenhouse_url(self):
        url = "https://boards.greenhouse.io/mycompany/jobs/4567890"
        assert detect_platform(url=url) == "greenhouse"

    def test_full_multi_step_validation(self, sample_profile: UserProfile):
        """All required fields across both steps should validate after mapping."""
        all_fields = [
            FormField(selector="#first_name", label="First Name", field_type="text", is_required=True),
            FormField(selector="#email", label="Email", field_type="email", is_required=True),
            FormField(selector="#linkedin", label="LinkedIn", field_type="text", is_required=False),
        ]
        mapped = map_profile_to_fields(sample_profile, all_fields)
        errors = validate_fields(mapped)
        assert errors == [], f"Unexpected validation errors: {errors}"
