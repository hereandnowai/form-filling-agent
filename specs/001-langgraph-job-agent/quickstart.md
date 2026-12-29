# Quickstart: LangGraph Job Application Agent

## Prerequisites

1. **Python 3.11+** installed.
2. **Ollama** installed and running on `localhost:11434`.
3. Pull the required model:
   ```bash
   ollama pull gpt-oss:20b
   ```
4. Install dependencies:
   ```bash
   pip install langgraph langchain-ollama playwright pypdf python-dotenv
   playwright install chromium
   ```

## Setup

1. Place your resume in the project root as `resume.pdf`.
2. Configure your basic details in `config.py`.
3. Create a `.env` file if needed (though core logic is local).

## Running the Agent

```bash
python -m src.main --url "https://jobs.lever.co/example/apply"
```

## Troubleshooting
- **Connection Error**: Ensure Ollama is running.
- **Model Not Found**: Verify `gpt-oss:20b` is listed in `ollama list`.
- **Browser Issues**: Run `playwright install` to ensure browser binaries are present.
