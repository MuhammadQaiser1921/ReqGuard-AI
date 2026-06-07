# Requirements Ambiguity and Conflict Detector (ReqGuard-AI)

An AI-powered requirements quality analyzer.

It accepts requirement text and/or PDF files, splits content into clear statements, and produces:
- ambiguity findings
- conflict findings
- improved requirement rewrites
- statement type classification (functional or non-functional)
- summary and actionable suggestions

The system uses Gemini API (not localhost model) and includes a chat-style web UI with saved history.

## Baseline and Contribution

### Selected Baseline
- Paper: FNReq-Net: A Hybrid Computational Framework for Functional and Non-Functional Requirements Classification (2023), Summra Saleem et al.
- Baseline capability: classification of requirements into Functional and Non-Functional categories.

### Limitation of Baseline
FNReq-Net focuses on FR/NFR classification and does not provide end-to-end requirements quality workflow features such as ambiguity detection, contradiction/conflict detection, rewriting, stakeholder guidance, conversational interaction, and report export.

### Improvement in This Project
This project extends baseline FR/NFR classification into a practical Requirements Engineering Assistant by adding:
- ambiguity analysis
- conflict identification
- requirement refinement and rewrite generation
- summary and actionable suggestions
- chat-based interaction with previous context
- PDF input and PDF report generation

## What Is Implemented

### Core Analysis
- Single unified analysis request to Gemini for:
  - executive summary
  - ambiguity detection
  - conflict detection
  - improved requirements (with per-item summary and suggestions)
  - statement type classification (`functional`, `non-functional`, fallback `unknown`)
- Heuristic fallback when model response fails or quota/rate limits occur.
- Post-processing enforcement to keep improved requirements clearer and less conflicting.

### Input Handling
- Plain text input.
- PDF upload input.
- Mixed input (text + one or more PDFs) in a single request.
- Paragraph-to-statement segmentation:
  - long paragraphs are split into sentence-level requirement statements
  - inline numbered/bulleted content is separated into atomic statements

### Chat and Persistence
- Persistent chat storage using SQLite.
- Continue analysis in the same chat (`chat_id`) by appending new input.
- Store input source metadata (`text`, `pdf`, `mixed`) and uploaded file names.
- List chats, load one chat, delete one chat, or clear all chats.

### Reporting
- Download analysis report as PDF from saved chats.
- Report includes summary, stats, improved requirements, ambiguities, and conflicts.

### Web UI/UX
- Chat-style UI with previous chats sidebar.
- New chat and history navigation flow.
- Better loading feedback and cleaner section rendering.
- Original statements table includes statement type classification.
- Scrollable areas and reduced blank-space layout issues.

### Security and Reliability
- Gemini API key is not printed in console logs.
- API key sent as request header to Gemini (`x-goog-api-key`).
- Optional app-level API key protection for `/analyze` via `X-API-Key`.
- Rate limiting on `/analyze`.
- Security headers enabled (CSP, X-Frame-Options, nosniff, etc.).
- Readiness endpoint to verify model availability.

## Tech Stack
- Backend: FastAPI
- LLM Provider: Gemini API
- HTTP Client: httpx
- Validation: Pydantic v2
- PDF Read: pypdf
- Storage: SQLite
- Frontend: HTML + CSS + Vanilla JS

## Project Structure (Simplified)
- `app/main.py`: FastAPI routes, request parsing, upload handling, chat APIs
- `app/orchestrator/pipeline.py`: segmentation + unified analysis flow
- `app/agents/statement_agent.py`: text/paragraph-to-statement segmentation
- `app/services/unified_analysis.py`: Gemini prompt + parsing + fallback logic
- `app/llm/gemini_client.py`: Gemini API client with retries/backoff
- `app/services/chat_store.py`: SQLite chat persistence
- `app/services/pdf_export.py`: multi-page PDF report generator
- `app/static/`: frontend files (`index.html`, `styles.css`, `app.js`)

## API Endpoints
- `GET /` service metadata
- `GET /app` web UI
- `GET /health` basic health check
- `GET /health/ready` model readiness check
- `POST /analyze` analyze requirements (json or multipart)
- `GET /chats` list saved chats
- `GET /chats/{chat_id}` get one chat
- `DELETE /chats/{chat_id}` delete one chat
- `DELETE /chats` clear all chats
- `GET /chats/{chat_id}/report.pdf` download report PDF

## Analyze Request Examples

### JSON
```json
{
  "text": "The system should be fast. Response time shall be under 200 ms.",
  "domain": "ecommerce"
}
```

### Continue Existing Chat
```json
{
  "chat_id": "<existing-chat-id>",
  "text": "Also add role-based access control and audit logs."
}
```

### Multipart
- Send form fields:
  - `text` (optional)
  - `domain` (optional)
  - `chat_id` (optional)
  - `files` (one or many PDF files)

## Response Shape (Short)
```json
{
  "summary": "...",
  "stats": {
    "statement_count": 3,
    "ambiguity_count": 2,
    "conflict_count": 1
  },
  "statements": [
    {
      "id": "R001",
      "text": "...",
      "requirement_type": "functional"
    }
  ],
  "ambiguities": [],
  "conflicts": [],
  "improved_requirements": [
    {
      "id": "R001",
      "text": "...",
      "summary": "...",
      "suggestions": ["...", "..."]
    }
  ]
}
```

## Setup
1. Create and activate virtual environment.
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Create `.env` (or copy from `.env.example` if present).
4. Add required config:
   - `GEMINI_API_KEY=<your_key>`
5. Run server:
   - `uvicorn app.main:app --reload`

## Quick Start (PowerShell)
1. Start API:
   - `./scripts/run_api.ps1`
2. Check readiness:
   - open `http://127.0.0.1:8000/health/ready`
3. Send sample request:
   - `./scripts/invoke_analyze.ps1`
4. Open UI:
   - `http://127.0.0.1:8000/app`

## Important Runtime Notes
- If Gemini is unavailable, `/health/ready` returns `503`.
- If `/analyze` rate limit is exceeded, returns `429`.
- If optional app API key is enabled and missing/invalid, returns `401`.
- If uploaded files are not PDF, returns `400`.
- If Gemini quota is exhausted, fallback logic still returns useful structured analysis.

## Assignment Alignment
- Python-based AI system
- LLM API integration (Gemini)
- Prompt-based analysis pipeline
- Structured output suitable for report + viva demonstration
- Includes architecture-ready components and traceable endpoint flow
