"""Unit tests for resume parsing and config loading."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.models.schemas import UserProfile
from src.tools.resume import extract_text_from_pdf, load_config_profile


class TestConfigLoading:
    """Tests for loading user profile from config.py."""

    def test_load_config_profile_returns_user_profile(self):
        profile = load_config_profile("config.py")
        assert isinstance(profile, UserProfile)

    def test_load_config_profile_has_first_name(self):
        profile = load_config_profile("config.py")
        assert profile.first_name == "Ruthran"

    def test_load_config_profile_has_last_name(self):
        profile = load_config_profile("config.py")
        assert profile.last_name == "RAGHAVAN"

    def test_load_config_profile_has_email(self):
        profile = load_config_profile("config.py")
        assert profile.email == "ruthran@hereandnow.co.in"

    def test_load_config_profile_has_skills(self):
        profile = load_config_profile("config.py")
        assert len(profile.skills) > 0
        assert "Python" in profile.skills

    def test_load_config_profile_has_experience_years(self):
        profile = load_config_profile("config.py")
        assert profile.total_years_of_experience == 10

    def test_load_config_profile_missing_file_raises(self):
        with pytest.raises(FileNotFoundError):
            load_config_profile("nonexistent_config.py")


class TestPdfExtraction:
    """Tests for PDF text extraction."""

    def test_extract_text_from_existing_pdf(self):
        pdf_path = Path("profile-ruthran-raghavan/profile-of-ruthran-raghavan-chief-ai-scientist-here-and-now-ai.pdf")
        if not pdf_path.exists():
            pytest.skip("Test PDF not available")
        text = extract_text_from_pdf(pdf_path)
        assert len(text) > 0

    def test_extract_text_missing_pdf_raises(self):
        with pytest.raises(FileNotFoundError):
            extract_text_from_pdf("nonexistent.pdf")
