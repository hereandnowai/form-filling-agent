"""Integration test for the single-page form fill flow."""

from __future__ import annotations

import asyncio

import pytest

from src.models.schemas import FormField, UserProfile


MOCK_HTML = """
<!DOCTYPE html>
<html>
<head><title>Job Application</title></head>
<body>
<form id="application-form" action="/apply" method="POST">
    <label for="first_name">First Name</label>
    <input type="text" id="first_name" name="first_name" required />

    <label for="last_name">Last Name</label>
    <input type="text" id="last_name" name="last_name" required />

    <label for="email">Email</label>
    <input type="email" id="email" name="email" required />

    <label for="phone">Phone</label>
    <input type="tel" id="phone" name="phone" />

    <label for="linkedin">LinkedIn URL</label>
    <input type="url" id="linkedin" name="linkedin" />

    <label for="resume">Upload Resume</label>
    <input type="file" id="resume" name="resume" required />

    <button type="submit">Apply</button>
</form>
</body>
</html>
"""


@pytest.fixture
def sample_profile() -> UserProfile:
    return UserProfile(
        first_name="Ruthran",
        last_name="RAGHAVAN",
        email="ruthran@hereandnow.co.in",
        phone="+91 8939561000",
        linkedin_url="https://www.linkedin.com/in/ruthranraghavan",
        github_url="https://github.com/hereandnowai",
        skills=["Python", "Django", "Flask"],
        total_years_of_experience=10,
    )


@pytest.fixture
def mock_detected_fields() -> list[FormField]:
    return [
        FormField(
            selector="#first_name",
            name="first_name",
            field_type="text",
            label="First Name",
            is_required=True,
        ),
        FormField(
            selector="#last_name",
            name="last_name",
            field_type="text",
            label="Last Name",
            is_required=True,
        ),
        FormField(
            selector="#email",
            name="email",
            field_type="email",
            label="Email",
            is_required=True,
        ),
        FormField(
            selector="#phone",
            name="phone",
            field_type="tel",
            label="Phone",
            is_required=False,
        ),
        FormField(
            selector="#linkedin",
            name="linkedin",
            field_type="url",
            label="LinkedIn URL",
            is_required=False,
        ),
        FormField(
            selector="#resume",
            name="resume",
            field_type="file",
            label="Upload Resume",
            is_required=True,
        ),
    ]


class TestSinglePageFillFlow:
    """Integration tests for the single-page job application fill flow."""

    def test_profile_fields_can_map_to_form_fields(
        self, sample_profile: UserProfile, mock_detected_fields: list[FormField]
    ):
        """Verify that all standard profile fields can be mapped to form fields."""
        from src.agents.nodes.map_fields import map_profile_to_fields

        filled = map_profile_to_fields(sample_profile, mock_detected_fields)
        filled_map = {f.selector: f.value for f in filled if f.value}

        assert filled_map.get("#first_name") == "Ruthran"
        assert filled_map.get("#last_name") == "RAGHAVAN"
        assert filled_map.get("#email") == "ruthran@hereandnow.co.in"
        assert filled_map.get("#phone") == "+91 8939561000"
        assert filled_map.get("#linkedin") == "https://www.linkedin.com/in/ruthranraghavan"

    def test_required_field_validation(
        self, mock_detected_fields: list[FormField]
    ):
        """Verify that validation catches unfilled required fields."""
        from src.agents.nodes.validate import validate_fields

        # Leave all values empty
        errors = validate_fields(mock_detected_fields)
        required_names = [f.name for f in mock_detected_fields if f.is_required]
        assert len(errors) >= len(required_names)

    def test_filled_fields_pass_validation(
        self, sample_profile: UserProfile, mock_detected_fields: list[FormField]
    ):
        """Verify that correctly filled fields pass validation."""
        from src.agents.nodes.map_fields import map_profile_to_fields
        from src.agents.nodes.validate import validate_fields

        filled = map_profile_to_fields(sample_profile, mock_detected_fields)
        # Mark file fields as filled for test purposes (file upload needs special handling)
        for f in filled:
            if f.field_type == "file":
                f.value = "resume.pdf"

        errors = validate_fields(filled)
        assert len(errors) == 0, f"Unexpected validation errors: {errors}"
