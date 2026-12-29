"""Integration tests for full profile extraction flow (config.py + PDF merge)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from src.models.schemas import UserProfile


PDF_PATH = "profile-ruthran-raghavan/profile-of-ruthran-raghavan-chief-ai-scientist-here-and-now-ai.pdf"


class TestProfileExtractionFlow:
    """End-to-end tests for the extract_profile node merging config + PDF data."""

    def test_config_only_profile_has_required_fields(self):
        """Profile loaded from config.py alone should have name, email, phone."""
        from src.tools.resume import load_config_profile

        profile = load_config_profile("config.py")
        assert profile.first_name
        assert profile.last_name
        assert profile.email
        assert profile.phone

    def test_pdf_text_contains_profile_name(self):
        """PDF resume text should mention the user's name."""
        from src.tools.resume import extract_text_from_pdf

        pdf = Path(PDF_PATH)
        if not pdf.exists():
            pytest.skip("Test PDF not available")
        text = extract_text_from_pdf(pdf)
        # Name appears in the PDF in some form
        assert "ruthran" in text.lower() or "raghavan" in text.lower()

    def test_extract_profile_node_returns_merged_state(self):
        """extract_profile node should return a state dict with user_profile populated."""
        from src.agents.nodes.extract_profile import extract_profile_node

        state = {"url": "https://example.com/jobs/apply", "user_profile": None}
        result = extract_profile_node(state)

        assert "user_profile" in result
        profile_data = result["user_profile"]
        # Should be a dict (serialized UserProfile)
        assert isinstance(profile_data, dict)
        assert profile_data["first_name"] == "Ruthran"
        assert profile_data["email"] == "ruthran@hereandnow.co.in"
        assert len(profile_data["skills"]) > 0

    def test_extract_profile_node_sets_current_step(self):
        """After profile extraction the current_step should advance."""
        from src.agents.nodes.extract_profile import extract_profile_node

        state = {"url": "https://example.com/jobs/apply", "user_profile": None}
        result = extract_profile_node(state)
        assert result.get("current_step") == "profile_extracted"

    def test_extract_profile_includes_pdf_summary_when_available(self):
        """When a PDF resume is found, the profile should include a summary."""
        pdf = Path(PDF_PATH)
        if not pdf.exists():
            pytest.skip("Test PDF not available")

        from src.agents.nodes.extract_profile import extract_profile_node

        state = {"url": "https://example.com/jobs/apply", "user_profile": None}
        result = extract_profile_node(state)
        profile_data = result["user_profile"]
        # summary should be non-empty when PDF is available
        assert profile_data.get("summary", "") != ""

    def test_profile_accuracy_against_config(self):
        """Extracted profile should exactly match config.py source values."""
        from src.agents.nodes.extract_profile import extract_profile_node

        state = {"url": "https://example.com/jobs/apply", "user_profile": None}
        result = extract_profile_node(state)
        p = result["user_profile"]

        assert p["first_name"] == "Ruthran"
        assert p["last_name"] == "RAGHAVAN"
        assert p["phone"] == "+91 8939561000"
        assert p["linkedin_url"] == "https://www.linkedin.com/in/ruthranraghavan"
        assert p["github_url"] == "https://github.com/hereandnowai"
        assert p["total_years_of_experience"] == 10
