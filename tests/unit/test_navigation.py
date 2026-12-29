"""Unit tests for multi-step navigation logic."""

from __future__ import annotations

import pytest

from src.agents.nodes.analyze_page import raw_elements_to_form_fields
from src.tools.browser import detect_navigation_buttons, detect_platform


class TestNavigationButtonDetection:
    """Tests for detecting Next/Continue/Submit buttons on pages."""

    def test_detects_next_button(self):
        buttons = detect_navigation_buttons([
            {"text": "Next", "type": "button", "selector": "#next-btn"},
        ])
        assert buttons["has_next"] is True
        assert buttons["next_selector"] == "#next-btn"

    def test_detects_continue_button(self):
        buttons = detect_navigation_buttons([
            {"text": "Continue", "type": "submit", "selector": "#continue"},
        ])
        assert buttons["has_next"] is True
        assert buttons["next_selector"] == "#continue"

    def test_detects_submit_button(self):
        buttons = detect_navigation_buttons([
            {"text": "Submit Application", "type": "submit", "selector": "#submit"},
        ])
        assert buttons["has_submit"] is True
        assert buttons["submit_selector"] == "#submit"

    def test_no_navigation_buttons(self):
        buttons = detect_navigation_buttons([])
        assert buttons["has_next"] is False
        assert buttons["has_submit"] is False
        assert buttons["has_previous"] is False

    def test_detects_back_button(self):
        buttons = detect_navigation_buttons([
            {"text": "Back", "type": "button", "selector": "#back-btn"},
        ])
        assert buttons["has_previous"] is True

    def test_mixed_buttons(self):
        buttons = detect_navigation_buttons([
            {"text": "Previous", "type": "button", "selector": "#prev"},
            {"text": "Next Step", "type": "button", "selector": "#next"},
        ])
        assert buttons["has_next"] is True
        assert buttons["has_previous"] is True
        assert buttons["has_submit"] is False


class TestPlatformDetection:
    """Tests for detecting the ATS platform from URL/HTML."""

    def test_greenhouse_url(self):
        platform = detect_platform(url="https://boards.greenhouse.io/company/jobs/123")
        assert platform == "greenhouse"

    def test_lever_url(self):
        platform = detect_platform(url="https://jobs.lever.co/company/abc-123")
        assert platform == "lever"

    def test_workday_url(self):
        platform = detect_platform(url="https://company.wd5.myworkdayjobs.com/en-US/careers")
        assert platform == "workday"

    def test_unknown_platform(self):
        platform = detect_platform(url="https://example.com/careers/apply")
        assert platform == "generic"

    def test_greenhouse_html_fallback(self):
        html = '<div id="app_body" class="greenhouse-application">...</div>'
        platform = detect_platform(url="https://apply.example.com", html=html)
        assert platform == "greenhouse"
