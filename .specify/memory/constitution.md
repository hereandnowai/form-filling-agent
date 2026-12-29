<!--
[SYNC IMPACT REPORT]
- Version change: null → 1.0.0 (Initial ratification for Form-Filling Agent)
- List of modified principles:
  - [PRINCIPLE_1_NAME] → I. Minimalist & Clean Design
  - [PRINCIPLE_2_NAME] → II. Simple & Modern Architecture
  - [PRINCIPLE_3_NAME] → III. Reliable Form Interaction (NON-NEGOTIABLE)
  - [PRINCIPLE_4_NAME] → IV. Modular Tooling
  - [PRINCIPLE_5_NAME] → V. Scalable Guidance
- Added sections: Development Guidelines, Review & Quality Process
- Templates requiring updates:
  - .specify/templates/plan-template.md (✅ updated)
  - .specify/templates/spec-template.md (✅ updated)
  - .specify/templates/tasks-template.md (✅ updated)
- Follow-up TODOs: None.
-->

# Form-Filling Agent Constitution

## Core Principles

### I. Minimalist & Clean Design
The agent MUST maintain a minimalist codebase. Every component must have a single, clear responsibility. Code should be clean, well-formatted, and easy to navigate. Prioritize readability over cleverness.
**Rationale**: Clean code reduces technical debt and allows for easier maintenance and faster onboarding.

### II. Simple & Modern Architecture
The project MUST utilize modern AI patterns (such as tool-calling and structured outputs) while avoiding over-engineering. The architecture MUST remain simple enough for any developer to understand within minutes. Leverage standard libraries and well-maintained frameworks.
**Rationale**: Simplicity ensures agility, while modern standards ensure the agent remains competitive and functional with the latest LLM capabilities.

### III. Reliable Form Interaction (NON-NEGOTIABLE)
The agent MUST ensure 100% accuracy and reliability when filling forms. Every input MUST be validated against the form's requirements before submission. Every form submission MUST be verified for success.
**Rationale**: The primary value of the agent is accuracy; a single error in form filling can lead to significant user impact.

### IV. Modular Tooling
All functions and tools used by the agent MUST be modular and independently testable. New capabilities should be added as distinct, decoupled modules rather than being tightly coupled with existing logic.
**Rationale**: Modularity enables scale and allows for isolated testing of high-risk components.

### V. Scalable Guidance
The project MUST follow standardized documentation and guidance patterns. Maintain clear versioning for the agent and its tools. All changes must be traceable back to requirements.
**Rationale**: Consistent guidance ensures that as the project grows, it remains structured and auditable.

## Development Guidelines
The core development focus is on high reliability and maintainable TypeScript code.
- **Technology Stack**: TypeScript/Node.js is the required runtime.
- **Testing Discipline**: Unit tests are required for all utility functions. Integration tests are MANDATORY for every supported form type.
- **Security**: No hardcoded secrets; use environment variables. Sanitize all user-provided data.

## Review & Quality Process
Every change to the codebase must undergo rigorous quality checks.
- **Gatekeeping**: All logic changes MUST be accompanied by relevant tests.
- **Principle Check**: Every PR review must specifically verify compliance with Principle I (Minimalist Design) and Principle III (Reliable Interaction).
- **Documentation**: Updates to features MUST include corresponding updates to `README.md` and relevant specification files.

## Governance
This section outlines the rules for maintaining and amending the project's core guidance.
- This constitution is the ultimate arbiter of project decisions.
- Any departures from these principles must be documented and justified.
- Amendments require a version bump following semantic versioning rules.

**Version**: 1.0.0 | **Ratified**: 2026-02-08 | **Last Amended**: 2026-02-08
