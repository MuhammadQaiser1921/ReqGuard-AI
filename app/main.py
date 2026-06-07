import io
from dataclasses import dataclass
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from fastapi.responses import FileResponse
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pypdf import PdfReader

from app.core.config import settings
from app.core.errors import LLMServiceUnavailableError
from app.core.logging import configure_logging
from app.core.security import InMemoryRateLimiter
from app.models.schemas import AnalysisReport, AnalyzeRequest
from app.orchestrator.pipeline import RequirementsAnalysisPipeline
from app.services.chat_store import ChatStore
from app.services.pdf_export import ReportPdfBuilder

configure_logging()
app = FastAPI(title="Requirements Ambiguity and Conflict Detector", version="1.0.0")
pipeline = RequirementsAnalysisPipeline()
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
DATA_DIR = BASE_DIR.parent / "data"
rate_limiter = InMemoryRateLimiter(limit=settings.rate_limit_per_minute)
chat_store = ChatStore(db_path=DATA_DIR / "chats.db")
pdf_builder = ReportPdfBuilder()

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


def _extract_pdf_text(file_bytes: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Unable to read the uploaded PDF.") from exc

    pages: list[str] = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n".join(pages).strip()


@dataclass
class ParsedAnalyzeInput:
    request: AnalyzeRequest
    chat_id: str | None
    raw_input_text: str
    source_type: str
    uploaded_files: list[str]


async def _parse_analysis_request(http_request: Request) -> ParsedAnalyzeInput:
    content_type = http_request.headers.get("content-type", "").lower()
    parts: list[str] = []
    domain: str | None = None
    chat_id: str | None = None
    uploaded_files: list[str] = []
    raw_text = ""

    if "application/json" in content_type:
        payload = await http_request.json()
        text = str(payload.get("text", "")).strip()
        raw_text = text
        chat_id = str(payload.get("chat_id", "")).strip() or None
        domain = payload.get("domain") or None
        if text:
            parts.append(text)
    else:
        form = await http_request.form()
        text = str(form.get("text", "")).strip()
        raw_text = text
        chat_id = str(form.get("chat_id", "")).strip() or None
        domain = form.get("domain") or None
        if text:
            parts.append(text)

        uploads = []
        uploads.extend(
            item
            for item in form.getlist("files")
            if item is not None and getattr(item, "filename", "")
        )

        uploaded_file = form.get("file")
        if uploaded_file is not None and getattr(uploaded_file, "filename", ""):
            uploads.append(uploaded_file)

        for upload in uploads:
            filename = str(upload.filename).lower()
            if not filename.endswith(".pdf"):
                raise HTTPException(status_code=400, detail="Only PDF files are supported.")
            uploaded_files.append(str(upload.filename))
            parts.append(_extract_pdf_text(await upload.read()))

    final_text = "\n\n".join(part for part in parts if part).strip()
    if not final_text:
        raise HTTPException(
            status_code=400,
            detail="Please provide requirement text or a readable PDF.",
        )

    if len(final_text) < 20 and not chat_id:
        raise HTTPException(
            status_code=400,
            detail="Please provide at least 20 characters of requirement text or a readable PDF.",
        )

    source_type = "text"
    if uploaded_files and raw_text:
        source_type = "mixed"
    elif uploaded_files:
        source_type = "pdf"

    return ParsedAnalyzeInput(
        request=AnalyzeRequest(text=final_text, domain=str(domain).strip() if domain else None),
        chat_id=chat_id,
        raw_input_text=raw_text,
        source_type=source_type,
        uploaded_files=uploaded_files,
    )


def _merge_uploaded_files(existing: list[str], incoming: list[str]) -> list[str]:
    merged: list[str] = []
    seen: set[str] = set()
    for name in [*existing, *incoming]:
        key = str(name).strip()
        if not key or key in seen:
            continue
        seen.add(key)
        merged.append(key)
    return merged


def _merge_source_type(existing: str, incoming: str) -> str:
    if existing == incoming:
        return existing
    if "mixed" in {existing, incoming}:
        return "mixed"
    return "mixed"


def _append_input(existing: str, incoming: str) -> str:
    existing_clean = str(existing or "").strip()
    incoming_clean = str(incoming or "").strip()
    if existing_clean and incoming_clean:
        return f"{existing_clean}\n{incoming_clean}"
    return existing_clean or incoming_clean


def _chat_to_payload(chat) -> dict:
    return {
        "id": chat.id,
        "created_at": chat.created_at,
        "domain": chat.domain,
        "source_type": chat.source_type,
        "input_text": chat.input_text,
        "uploaded_files": chat.uploaded_files,
        "report": chat.report,
    }


@app.middleware("http")
async def security_and_rate_limit_middleware(request: Request, call_next):
    if request.url.path == "/analyze":
        client_ip = request.client.host if request.client else "unknown"
        if not await rate_limiter.allow(client_ip):
            return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded. Try again later."})

    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "style-src 'self' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "script-src 'self'; "
        "img-src 'self' data:; "
        "connect-src 'self'"
    )
    return response


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "service": "ReqGuard-AI",
        "status": "running",
        "ui": "/app",
        "health": "/health",
        "analyze": "/analyze",
        "docs": "/docs",
    }


@app.get("/favicon.ico")
async def favicon() -> FileResponse:
    return FileResponse(path=str(STATIC_DIR / "favicon.svg"), media_type="image/svg+xml")


@app.get("/app")
async def frontend_app() -> FileResponse:
    return FileResponse(path=str(STATIC_DIR / "index.html"), media_type="text/html")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/ready")
async def readiness() -> dict[str, str]:
    if await pipeline.is_ready():
        return {"status": "ready"}
    raise HTTPException(status_code=503, detail="LLM service unavailable")


@app.post("/analyze", response_model=AnalysisReport)
async def analyze_requirements(http_request: Request, response: Response) -> AnalysisReport:
    if settings.api_key:
        sent_api_key = http_request.headers.get("X-API-Key")
        if sent_api_key != settings.api_key:
            raise HTTPException(status_code=401, detail="Invalid or missing API key")

    try:
        parsed = await _parse_analysis_request(http_request)
        existing_chat = chat_store.get_chat(parsed.chat_id) if parsed.chat_id else None

        analysis_text = parsed.request.text
        domain = parsed.request.domain
        source_type = parsed.source_type
        uploaded_files = list(parsed.uploaded_files)
        if existing_chat is not None:
            analysis_text = _append_input(existing_chat.input_text, parsed.request.text)
            domain = domain or existing_chat.domain
            source_type = _merge_source_type(existing_chat.source_type, parsed.source_type)
            uploaded_files = _merge_uploaded_files(existing_chat.uploaded_files, parsed.uploaded_files)

        report = await pipeline.run(AnalyzeRequest(text=analysis_text, domain=domain))
        chat_id = chat_store.upsert_chat(
            chat_id=parsed.chat_id,
            domain=domain,
            source_type=source_type,
            input_text=analysis_text,
            uploaded_files=uploaded_files,
            report=report,
        )
        response.headers["X-Chat-Id"] = chat_id
        return report
    except HTTPException:
        raise
    except LLMServiceUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/chats")
async def list_chats(limit: int = 20) -> list[dict]:
    return [_chat_to_payload(item) for item in chat_store.list_chats(limit=limit)]


@app.get("/chats/{chat_id}")
async def get_chat(chat_id: str) -> dict:
    chat = chat_store.get_chat(chat_id)
    if chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")
    return _chat_to_payload(chat)


@app.delete("/chats")
async def clear_chats() -> dict[str, str]:
    chat_store.clear()
    return {"status": "cleared"}


@app.delete("/chats/{chat_id}")
async def delete_chat(chat_id: str) -> dict[str, str]:
    deleted = chat_store.delete_chat(chat_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Chat not found")
    return {"status": "deleted"}


@app.get("/chats/{chat_id}/report.pdf")
async def export_chat_pdf(chat_id: str) -> StreamingResponse:
    chat = chat_store.get_chat(chat_id)
    if chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")

    report = AnalysisReport.model_validate(chat.report)
    content = pdf_builder.build(
        title="ReqGuard-AI Analysis Report",
        report=report,
        input_text=chat.input_text,
    )
    filename = f"reqguard-report-{chat_id[:8]}.pdf"
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    return StreamingResponse(io.BytesIO(content), media_type="application/pdf", headers=headers)
