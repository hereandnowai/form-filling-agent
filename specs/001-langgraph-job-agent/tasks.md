# Tasks: LangGraph Job Application Agent

**Input**: Design documents from `/specs/001-langgraph-job-agent/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Test tasks are included below as part of the implementation strategy for each story.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project structure per implementation plan (src/agents, src/tools, src/models)
- [x] T002 Initialize Python project with dependencies: langgraph, langchain-ollama, playwright, pypdf, python-dotenv
- [x] T003 [P] Configure linting and formatting tools (Constitution I)
- [x] T004 [P] Establish modular library structure for new components (Constitution IV)
- [x] T005 [P] Setup environment configuration (OLLAMA_BASE_URL, etc.) in .env

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T006 [P] Create Pydantic models for UserProfile, FormField, and ApplicationState in src/models/schemas.py
- [x] T007 Implement basic Ollama connection wrapper using langchain-ollama in src/utils/llm.py
- [x] T008 [P] Setup Playwright browser utility in src/tools/browser.py
- [x] T009 [P] Implement resume text extraction utility using pypdf in src/tools/resume.py
- [x] T010 Define the base LangGraph StateGraph structure in src/agents/graphs/job_app_graph.py

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Single-Page Job Application (Priority: P1) 🎯 MVP

**Goal**: Apply for a job on a single-page form by mapping profile data to fields.

**Independent Test**: Provide a mock job application URL and verify that standard fields are populated correctly from config.py.

### Tests for User Story 1

- [x] T011 [P] [US1] Create unit tests for field identification logic in tests/unit/test_field_id.py
- [x] T012 [US1] Create integration test for single-page fill flow in tests/integration/test_single_page_fill.py

### Implementation for User Story 1

- [x] T013 [P] [US1] Implement `analyze_page` node to detect form fields via Playwright in src/agents/nodes/analyze_page.py
- [x] T014 [P] [US1] Implement `map_fields` node using ChatOllama to map profile to fields in src/agents/nodes/map_fields.py
- [x] T015 [US1] Implement `fill_form` node for basic text/email inputs in src/agents/nodes/fill_form.py
- [x] T016 [US1] Create main entry point to run the graph for a single URL in src/main.py
- [x] T017 [US1] Add basic form validation before submission (Constitution III) in src/agents/nodes/validate.py
- [x] T018 [US1] Add logging for Story 1 field mapping decisions

**Checkpoint**: User Story 1 is functional for single-page forms.

---

## Phase 4: User Story 2 - Profile Data Extraction (Priority: P2)

**Goal**: Extract and structure professional experience from PDF and config.py.

**Independent Test**: Compare extracted ApplicationState.user_profile against source documents for accuracy.

### Tests for User Story 2

- [x] T019 [P] [US2] Unit tests for resume parsing accuracy in tests/unit/test_resume_parser.py
- [x] T020 [US2] Integration test for full profile extraction flow in tests/integration/test_profile_extraction.py

### Implementation for User Story 2

- [x] T021 [P] [US2] Implement `extract_profile` node to merge data from config.py and PDF in src/agents/nodes/extract_profile.py
- [x] T022 [US2] Add LLM-based summary generation for "About me" fields in src/tools/resume.py
- [x] T023 [P] [US2] Implement experience item structuring logic in src/agents/nodes/extract_profile.py
- [x] T024 [US2] Integrate profile extraction node into the main LangGraph flow

**Checkpoint**: User Story 2 enables handling complex experience-based questions.

---

## Phase 5: User Story 3 - Multi-Portal Navigation (Priority: P3)

**Goal**: Handle multi-step forms and platform-specific navigation (Greenhouse, Lever).

**Independent Test**: Successfully complete a multi-step application form on a supported portal.

### Tests for User Story 3

- [x] T025 [P] [US3] Unit tests for multi-step navigation logic in tests/unit/test_navigation.py
- [x] T026 [US3] Integration test for Greenhouse multi-step application in tests/integration/test_greenhouse.py

### Implementation for User Story 3

- [x] T027 [US3] Enhance `analyze_page` to detect "Next" and "Continue" buttons in src/agents/nodes/analyze_page.py
- [x] T028 [US3] Update LangGraph flow to handle looping through multi-step forms in src/agents/graphs/job_app_graph.py
- [x] T029 [P] [US3] Implement platform-specific field detection rules in src/tools/browser.py
- [x] T030 [US3] Implement `validate_submission` node to verify success pages in src/agents/nodes/validate_submission.py

**Checkpoint**: User Story 3 enables automation across different platforms and multi-step flows.

---

## Phase 6: Polish & Cross-Cutting Concerns

- [x] T031 [P] Add screenshot capture on failure for debugging in src/utils/logger.py
- [x] T032 Implement user confirmation prompt before final submission (Constitution III) in src/main.py
- [x] T033 [P] Update README.md with usage examples and platform support list
- [x] T034 Optimize LLM prompt tokens for faster local execution
- [x] T035 Final verification run against all supported platforms

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: Prerequisite for everything.
- **Phase 2 (Foundational)**: Prerequisite for all User Stories.
- **Phase 3 (US1)**: MVP. Can be followed by US2 or US3.
- **Phase 4 (US2)** and **Phase 5 (US3)**: Can be implemented in parallel after Phase 3 is stable.

### Parallel Opportunities

- T003, T004, T005 (Setup)
- T006, T008, T009 (Foundational)
- T013, T014 (US1 Nodes)
- T021, T023 (US2 Extraction logic)

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Setup environment and foundation (Phase 1 & 2).
2. Implement basic page analysis and field mapping (US1).
3. Validate locally with a simple mock form.

### Incremental Delivery

- Add PDF parsing (US2) to handle richer data.
- Add multi-step support (US3) to expand portal compatibility.
- Finish with UX polish and safety checks.
