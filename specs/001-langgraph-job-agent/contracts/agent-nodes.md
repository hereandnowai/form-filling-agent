# Agent Node Contracts

## Node: `extract_profile`
- **Input**: Path to PDF resume and `config.py`.
- **Output**: Populated `UserProfile` object.
- **Responsibility**: Parse sources and use LLM to structure data.

## Node: `analyze_page`
- **Input**: Current URL.
- **Output**: List of `FormField` objects found on the page.
- **Responsibility**: Inspect DOM, identify relevant fields.

## Node: `map_fields`
- **Input**: `UserProfile` + `FormField` list.
- **Output**: `FormField` list with `value` populated.
- **Responsibility**: LLM-based logic to decide which profile detail fits which form field.

## Node: `fill_form`
- **Input**: Populated `FormField` list.
- **Output**: Success status + Screenshot.
- **Responsibility**: Browser automation to type/select/upload.

## Node: `validate_submission`
- **Input**: Current page state.
- **Output**: `submission_status`.
- **Responsibility**: Check for confirmation messages or errors post-click.
