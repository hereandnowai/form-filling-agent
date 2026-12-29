"""Unit tests for form field identification logic."""

from __future__ import annotations

from src.models.schemas import FormField


def _raw_elements_to_form_fields(elements: list[dict]) -> list[FormField]:
    """Convert raw browser-extracted dicts to FormField objects.

    This is the core field-identification logic being tested.
    """
    from src.agents.nodes.analyze_page import raw_elements_to_form_fields

    return raw_elements_to_form_fields(elements)


class TestFieldIdentification:
    """Tests for converting raw HTML elements into structured FormField objects."""

    def test_basic_text_field(self):
        raw = [
            {
                "selector": "#first_name",
                "name": "first_name",
                "type": "text",
                "label": "First Name",
                "required": True,
                "options": [],
            }
        ]
        fields = _raw_elements_to_form_fields(raw)
        assert len(fields) == 1
        assert fields[0].label == "First Name"
        assert fields[0].field_type == "text"
        assert fields[0].is_required is True

    def test_email_field(self):
        raw = [
            {
                "selector": "#email",
                "name": "email",
                "type": "email",
                "label": "Email Address",
                "required": True,
                "options": [],
            }
        ]
        fields = _raw_elements_to_form_fields(raw)
        assert len(fields) == 1
        assert fields[0].field_type == "email"

    def test_select_field_preserves_options(self):
        raw = [
            {
                "selector": "#country",
                "name": "country",
                "type": "select-one",
                "label": "Country",
                "required": False,
                "options": ["India", "USA", "UK"],
            }
        ]
        fields = _raw_elements_to_form_fields(raw)
        assert len(fields) == 1
        assert fields[0].field_type == "select-one"
        assert fields[0].options == ["India", "USA", "UK"]

    def test_file_upload_field(self):
        raw = [
            {
                "selector": "#resume",
                "name": "resume",
                "type": "file",
                "label": "Upload Resume",
                "required": True,
                "options": [],
            }
        ]
        fields = _raw_elements_to_form_fields(raw)
        assert len(fields) == 1
        assert fields[0].field_type == "file"
        assert fields[0].is_required is True

    def test_empty_input_returns_empty_list(self):
        fields = _raw_elements_to_form_fields([])
        assert fields == []

    def test_fields_without_selector_are_skipped(self):
        raw = [
            {
                "selector": "",
                "name": "",
                "type": "hidden",
                "label": "",
                "required": False,
                "options": [],
            },
            {
                "selector": "#visible",
                "name": "visible",
                "type": "text",
                "label": "Visible Field",
                "required": False,
                "options": [],
            },
        ]
        fields = _raw_elements_to_form_fields(raw)
        # Hidden fields with no selector should be skipped
        assert len(fields) == 1
        assert fields[0].selector == "#visible"

    def test_textarea_field(self):
        raw = [
            {
                "selector": "#cover_letter",
                "name": "cover_letter",
                "type": "textarea",
                "label": "Cover Letter",
                "required": False,
                "options": [],
            }
        ]
        fields = _raw_elements_to_form_fields(raw)
        assert len(fields) == 1
        assert fields[0].field_type == "textarea"
