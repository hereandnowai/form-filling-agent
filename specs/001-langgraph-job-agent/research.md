# Research: LangGraph Job Application Agent

## Decision 1: LangGraph State Management
**Decision**: Use a stateful graph where each node represents a major step in the application process (Extract, Navigate, Fill, Validate, Submit).
**Rationale**: Multi-step applications (like Workday) require persistent state. LangGraph's `StateGraph` allows for easy checkpointing and recovery.
**Alternatives considered**: LangChain's `SequentialChain` (too rigid), custom loop (harder to debug/trace).

## Decision 2: Local Model Integration (Ollama)
**Decision**: Use `ChatOllama` from `langchain-ollama` to connect to `gpt-oss:20b` at `localhost:11434`.
**Rationale**: User explicitly requested local execution for privacy and cost reasons. `gpt-oss:20b` is large enough to handle field mapping extraction.
**Alternatives considered**: OpenAI (rejected by user), llama.cpp directly (more boilerplate than Ollama).

## Decision 3: PDF Extraction
**Decision**: Use `pypdf` for initial text extraction and structured metadata extraction via LLM.
**Rationale**: `pypdf` is lightweight and handles most modern PDFs. The LLM will perform the "cleanup" and "structuring" of the raw text.
**Alternatives considered**: `pdfminer.six` (more complex), `OCR` (not needed for digital PDFs).

## Decision 4: Browser Automation
**Decision**: Playwright (Python).
**Rationale**: Playwright is faster, more reliable, and has better async support than Selenium. It handles modern web apps (React/Vue) more gracefully.
**Alternatives considered**: Selenium (slower), MechanicalSoup (cannot handle JavaScript forms).

## Best Practices
- **Prompt Engineering**: Use Few-Shot prompting for field mapping accuracy.
- **Error Handling**: Implement retry logic in nodes for flaky web elements.
- **Privacy**: Ensure resume data is only processed locally; avoid logging PII.
