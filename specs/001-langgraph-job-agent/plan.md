# Implementation Plan: LangGraph Job Application Agent

**Branch**: `001-langgraph-job-agent` | **Date**: 2026-02-08 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-langgraph-job-agent/spec.md`

## Summary

Build a Python-based AI agent using the **LangGraph** framework to automate job applications. The agent will use a local **Ollama** instance serving `gpt-oss:20b` to process user profile data (from `config.py` and PDF resumes) and map it to HTML form fields on job portals.

## Technical Context

**Language/Version**: Python 3.11+  
**Primary Dependencies**: `langgraph`, `langchain-ollama`, `playwright`, `pypdf`, `python-dotenv`  
**Storage**: Local JSON/File state for application tracking  
**Testing**: `pytest`  
**Target Platform**: Linux/macOS (Local)
**Project Type**: Python CLI Tool / State-machine Agent  
**Performance Goals**: < 120s per application (excluding manual triggers)  
**Constraints**: Must run locally on `localhost:11434` via Ollama; no external LLM API calls for core logic.  
**Scale/Scope**: Initial support for Greenhouse and Lever platforms.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **I. Minimalist & Clean Design**: Use LangGraph to maintain clear, modular state transitions.
- [x] **II. Simple & Modern Architecture**: State-machine based agent using standard LangChain/LangGraph patterns.
- [x] **III. Reliable Form Interaction**: Playwright for robust browser interaction + LLM validation of fields. (NON-NEGOTIABLE)
- [x] **IV. Modular Tooling**: Separate modules for CV Parsing, Web Scraping, and Form Filling.
- [x] **V. Scalable Guidance**: All agents and prompts stored in versioned spec/design docs.

## Project Structure

### Documentation (this feature)

```text
specs/001-langgraph-job-agent/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
└── tasks.md             # Phase 2 output
```

### Source Code (repository root)

```text
src/
├── agents/             # LangGraph definitions
│   ├── graphs/         # Main workflow graphs
│   └── nodes/          # Individual node logic (extract, fill, etc.)
├── tools/              # Agent tools (browser, parser)
│   ├── browser.py      # Playwright interactions
│   └── resume.py       # PDF/Config parsing
├── models/             # Schema/Entity definitions
└── utils/              # Config and logging helpers

tests/
├── integration/        # End-to-end flow tests
└── unit/               # Tool and node unit tests
```

**Structure Decision**: Option 1: Single project using a modular agent structure.
