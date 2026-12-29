# Form-Filling AI Agent

An AI-powered agent that automatically fills job application forms using your profile data.  
Built with **LangGraph**, **LangChain + Ollama**, and **Playwright**.

## Features

- **Single-page form filling** — detects input fields and maps your profile data automatically
- **PDF resume extraction** — pulls professional summary and experience from your resume PDF
- **Multi-step form support** — handles multi-page applications (Next / Continue / Submit detection)
- **Platform detection** — recognises Greenhouse, Lever, Workday, iCIMS, SmartRecruiters, and more
- **LLM-powered mapping** — uses a local LLM via Ollama to resolve ambiguous field mappings
- **Safety confirmation** — requires user approval before final submission

## Quick Start

### Prerequisites

- Python 3.11+
- [Ollama](https://ollama.ai) running locally with a model pulled (default: `gpt-oss:20b`)
- Chromium (installed automatically by Playwright)

### Installation

```bash
# Clone and enter the project
cd form-filling-agent

# Create virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate
pip install -e .

# Install Playwright browsers
playwright install chromium
```

### Configuration

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your settings:
   ```
   OLLAMA_BASE_URL=http://localhost:11434
   OLLAMA_MODEL=gpt-oss:20b
   HEADLESS=true
   LOG_LEVEL=INFO
   ```

3. Update `config.py` with your personal profile data (name, email, phone, skills, etc.)

4. Place your PDF resume in the project (the agent auto-discovers `profile-*/**/*.pdf` or `resume*.pdf`).

### Usage

```bash
# Fill a job application form
python -m src.main --url "https://boards.greenhouse.io/company/jobs/12345"

# Skip confirmation prompt
python -m src.main --url "https://example.com/apply" --no-confirm
```

The agent will:
1. Load your profile from `config.py` and enrich it with your PDF resume
2. Navigate to the application URL
3. Detect form fields on the page
4. Map your profile data to the fields
5. Fill the form and validate required fields
6. Ask for your confirmation before submission

## Architecture

```
extract_profile → analyze_page → map_fields → fill_form → validate
                       ↑                                      │
                       └──────── (multi-step loop) ───────────┘
                                                              │
                                                   validate_submission → END
```

### Key Components

| Module | Purpose |
|--------|---------|
| `src/agents/nodes/extract_profile.py` | Loads config.py + PDF resume, merges profile data |
| `src/agents/nodes/analyze_page.py` | Detects form fields and navigation buttons via Playwright |
| `src/agents/nodes/map_fields.py` | Maps profile data to fields (keyword + LLM fallback) |
| `src/agents/nodes/fill_form.py` | Fills form inputs via Playwright |
| `src/agents/nodes/validate.py` | Checks required fields are filled |
| `src/agents/nodes/validate_submission.py` | Verifies submission success page |
| `src/tools/browser.py` | Playwright utilities, platform detection |
| `src/tools/resume.py` | PDF parsing, config loading, LLM summary generation |

## Supported Platforms

| Platform | Status |
|----------|--------|
| Greenhouse | ✅ Detected |
| Lever | ✅ Detected |
| Workday | ✅ Detected |
| iCIMS | ✅ Detected |
| SmartRecruiters | ✅ Detected |
| Jobvite | ✅ Detected |
| Ashby | ✅ Detected |
| Generic forms | ✅ Works |

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run unit tests only
pytest tests/unit/ -v

# Run integration tests only
pytest tests/integration/ -v
```

## Project Structure

```
form-filling-agent/
├── config.py                   # Your profile data
├── pyproject.toml              # Project config & dependencies
├── src/
│   ├── agents/
│   │   ├── graphs/
│   │   │   └── job_app_graph.py  # LangGraph state definition
│   │   └── nodes/
│   │       ├── analyze_page.py
│   │       ├── extract_profile.py
│   │       ├── fill_form.py
│   │       ├── map_fields.py
│   │       ├── validate.py
│   │       └── validate_submission.py
│   ├── models/
│   │   └── schemas.py           # Pydantic data models
│   ├── tools/
│   │   ├── browser.py           # Playwright utilities
│   │   └── resume.py            # PDF + config parsing
│   ├── utils/
│   │   ├── config.py            # Environment config
│   │   ├── llm.py               # Ollama LLM factory
│   │   └── logger.py            # Logging + screenshots
│   └── main.py                  # CLI entry point
└── tests/
    ├── unit/
    │   ├── test_field_id.py
    │   ├── test_navigation.py
    │   └── test_resume_parser.py
    └── integration/
        ├── test_greenhouse.py
        ├── test_profile_extraction.py
        └── test_single_page_fill.py
```

## License

Private — for personal use.
