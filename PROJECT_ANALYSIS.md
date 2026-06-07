# Project Analysis, Baseline Mapping, and Execution Guide

## 1. Selected Subtopic and Baseline

### Subtopic
AI agent for software requirements analysis with Functional vs Non-Functional Requirements (FR/NFR) classification as a baseline capability.

### Baseline Research Paper
Summra Saleem et al. (2023), FNReq-Net: A Hybrid Computational Framework for Functional and Non-Functional Requirements Classification.

### Baseline Scope (What FNReq-Net Does)
FNReq-Net focuses on automatically classifying requirement statements into:
- Functional Requirements
- Non-Functional Requirements

### Baseline Limitation
FNReq-Net does not provide:
- ambiguity detection
- conflict identification between requirements
- automatic requirement rewriting
- stakeholder-facing suggestions
- conversational chat workflow
- automated report export as PDF

## 2. Proposed Improvement Over Baseline

This project extends the baseline from only FR/NFR classification into an end-to-end AI-Agent Requirements Engineering Assistant.

### Added Features in This Project
1. FR/NFR classification for each statement
2. Ambiguity analysis (vague, non-testable, incomplete wording)
3. Conflict detection across requirement pairs
4. Improved requirement rewriting (clear and measurable text)
5. Recommendation generation (summary + actionable suggestions)
6. Conversational chat workflow with previous history
7. Input support for text and PDF documents
8. Automated PDF report generation

Result: The system moves from a single-task classifier to a practical requirements quality assistant for real project workflows.

## 3. Method and Working Pipeline

The implemented pipeline is:

User Input (Text/PDF) -> Statement Segmentation -> Unified Gemini Analysis -> Validation + Fallback Heuristics -> Chat Persistence -> UI Rendering + PDF Export

### What happens internally
1. Input parser accepts JSON text or multipart form with PDF files.
2. Paragraphs are divided into atomic statements.
3. Each statement is assigned an ID (R001, R002, ...).
4. Unified analyzer calls Gemini once and requests structured JSON output.
5. Output includes statement type, ambiguities, conflicts, and improved requirements.
6. If model response fails, heuristic fallback still returns structured results.
7. Chat and analysis data are saved in SQLite.
8. Frontend displays previous chats and lets users continue in the same conversation.
9. Report can be downloaded as PDF from saved chats.

## 4. Why This Is Beyond a Basic Chatbot

This is a task-oriented AI system, not open-ended conversation only.

It has:
- deterministic API contract
- statement-level traceability
- typed output schema
- reliability logic (retry + fallback)
- persistent storage and reporting

## 5. Current Project Structure

Top-level layout:

- README.md
- PROJECT_ANALYSIS.md
- requirements.txt
- app/
	- main.py
	- agents/
		- statement_agent.py
	- orchestrator/
		- pipeline.py
	- llm/
		- gemini_client.py
	- services/
		- unified_analysis.py
		- chat_store.py
		- pdf_export.py
	- models/
		- schemas.py
	- core/
		- config.py
		- security.py
		- logging.py
	- static/
		- index.html
		- styles.css
		- app.js
- scripts/
	- run_api.ps1
	- invoke_analyze.ps1
- tests/
	- test_api.py
	- test_statement_agent.py

## 6. Prerequisites

Before running the project, ensure:
1. Python 3.10 or newer is installed.
2. Internet access is available (Gemini is cloud API-based).
3. A Gemini API key is available.
4. PowerShell is available (for provided scripts on Windows).

## 7. Installation and Setup

1. Open terminal in project root.
2. Create virtual environment:

	 python -m venv .venv

3. Activate virtual environment (PowerShell):

	 .\.venv\Scripts\Activate.ps1

4. Install dependencies:

	 pip install -r requirements.txt

5. Configure environment variables in .env:
- GEMINI_API_KEY=your_key_here
- Optional: API_KEY=your_local_api_guard
- Optional: RATE_LIMIT_PER_MINUTE=60
- Optional: MAX_CONFLICT_PAIRS=120

## 8. How to Run

### Option A: Direct Uvicorn
Run:

uvicorn app.main:app --reload

Then open:
- UI: http://127.0.0.1:8000/app
- Health: http://127.0.0.1:8000/health
- Readiness: http://127.0.0.1:8000/health/ready

### Option B: PowerShell Script
Run:

./scripts/run_api.ps1

Send sample request:

./scripts/invoke_analyze.ps1

## 9. API Endpoints (Implemented)

- GET /health
- GET /health/ready
- POST /analyze
- GET /chats
- GET /chats/{chat_id}
- DELETE /chats
- DELETE /chats/{chat_id}
- GET /chats/{chat_id}/report.pdf

## 10. Output Artifacts Produced by the System

For each run, the system returns:
1. Summary
2. Stats (statement_count, ambiguity_count, conflict_count)
3. Statements (with FR/NFR type)
4. Ambiguity issues
5. Conflict issues
6. Improved requirements (text + summary + suggestions)

## 11. Assignment Value and Contribution

Compared with baseline FNReq-Net, this project contributes an integrated AI-agent framework that supports practical requirements engineering workflows, not only classification. It is suitable for demonstration, documentation, and viva because it combines classification, diagnosis, correction, and reporting in one deployable system.

## 12. Suggested Future Enhancements

1. Confidence score for FR/NFR and each issue.
2. Domain-specific rule packs (healthcare, finance, e-commerce).
3. CSV/Excel export and traceability matrix output.
4. Fine-tuned model for requirement-domain language.
5. Multi-user authentication and role-based access for teams.
