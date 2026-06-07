from fastapi.testclient import TestClient

from app.core.errors import LLMServiceUnavailableError
from app.main import app
from app.models.schemas import AnalysisReport, AnalysisStats, ImprovedRequirement, RequirementStatement

client = TestClient(app)


def _improved(text: str) -> ImprovedRequirement:
    return ImprovedRequirement(
        id="R001",
        text=text,
        summary="Improved for clarity.",
        suggestions=["Add measurable acceptance criteria."],
    )


def test_root_endpoint() -> None:
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body["service"] == "ReqGuard-AI"
    assert body["docs"] == "/docs"


def test_security_headers_present() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.headers.get("x-content-type-options") == "nosniff"
    assert response.headers.get("x-frame-options") == "DENY"
    assert "default-src 'self'" in response.headers.get("content-security-policy", "")


def test_frontend_route_serves_html() -> None:
    response = client.get("/app")
    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")
    assert "ReqGuard-AI Console" in response.text


def test_readiness_endpoint_returns_503_when_not_ready(monkeypatch) -> None:
    async def _not_ready() -> bool:
        return False

    monkeypatch.setattr("app.main.pipeline.is_ready", _not_ready)
    response = client.get("/health/ready")
    assert response.status_code == 503


def test_analyze_returns_503_when_llm_unavailable(monkeypatch) -> None:
    async def _raise_unavailable(_request):
        raise LLMServiceUnavailableError("Ollama service is not reachable")

    monkeypatch.setattr("app.main.pipeline.run", _raise_unavailable)
    response = client.post(
        "/analyze",
        json={"text": "The system should be fast. Response time shall be under 200 ms.", "domain": "ecommerce"},
    )

    assert response.status_code == 503
    assert "Ollama service is not reachable" in response.json()["detail"]


def test_analyze_requires_api_key_when_configured(monkeypatch) -> None:
    monkeypatch.setattr("app.main.settings.api_key", "super-secret")
    response = client.post(
        "/analyze",
        json={"text": "The system should be fast. Response time shall be under 200 ms.", "domain": "ecommerce"},
    )

    assert response.status_code == 401
    assert "API key" in response.json()["detail"]


def test_analyze_rate_limit_returns_429(monkeypatch) -> None:
    async def _deny(_client: str) -> bool:
        return False

    monkeypatch.setattr("app.main.rate_limiter.allow", _deny)
    response = client.post(
        "/analyze",
        json={"text": "The system should be fast. Response time shall be under 200 ms.", "domain": "ecommerce"},
    )

    assert response.status_code == 429


def test_analyze_accepts_pdf_upload(monkeypatch) -> None:
    captured = {}

    def _extract_pdf_text(_file_bytes: bytes) -> str:
        return "The PDF says the system should be fast. Response time shall be under 200 ms."

    async def _run(request):
        captured["text"] = request.text
        return AnalysisReport(
            summary="ok",
            stats=AnalysisStats(statement_count=1, ambiguity_count=0, conflict_count=0),
            statements=[RequirementStatement(id="R001", text=request.text, requirement_type="functional")],
            ambiguities=[],
            conflicts=[],
            improved_requirements=[_improved(request.text)],
        )

    monkeypatch.setattr("app.main._extract_pdf_text", _extract_pdf_text)
    monkeypatch.setattr("app.main.pipeline.run", _run)

    response = client.post(
        "/analyze",
        data={"domain": "ecommerce"},
        files={"file": ("requirements.pdf", b"dummy", "application/pdf")},
    )

    assert response.status_code == 200
    assert "PDF says the system should be fast" in captured["text"]


def test_analyze_accepts_multiple_pdf_uploads(monkeypatch) -> None:
    captured = {"calls": 0}

    def _extract_pdf_text(_file_bytes: bytes) -> str:
        captured["calls"] += 1
        return f"PDF content chunk {captured['calls']}"

    async def _run(request):
        captured["text"] = request.text
        return AnalysisReport(
            summary="ok",
            stats=AnalysisStats(statement_count=1, ambiguity_count=0, conflict_count=0),
            statements=[RequirementStatement(id="R001", text=request.text, requirement_type="functional")],
            ambiguities=[],
            conflicts=[],
            improved_requirements=[_improved(request.text)],
        )

    monkeypatch.setattr("app.main._extract_pdf_text", _extract_pdf_text)
    monkeypatch.setattr("app.main.pipeline.run", _run)

    response = client.post(
        "/analyze",
        files=[
            ("files", ("a.pdf", b"a", "application/pdf")),
            ("files", ("b.pdf", b"b", "application/pdf")),
        ],
    )

    assert response.status_code == 200
    assert captured["calls"] == 2
    assert "PDF content chunk 1" in captured["text"]
    assert "PDF content chunk 2" in captured["text"]


def test_chats_list_includes_saved_analysis(monkeypatch) -> None:
    async def _run(request):
        return AnalysisReport(
            summary="saved",
            stats=AnalysisStats(statement_count=1, ambiguity_count=0, conflict_count=0),
            statements=[RequirementStatement(id="R001", text=request.text, requirement_type="functional")],
            ambiguities=[],
            conflicts=[],
            improved_requirements=[_improved(request.text)],
        )

    monkeypatch.setattr("app.main.pipeline.run", _run)
    client.delete("/chats")

    response = client.post(
        "/analyze",
        json={
            "text": "The system should respond within 200 ms for 95 percent of requests.",
            "domain": "ecommerce",
        },
    )
    assert response.status_code == 200

    history = client.get("/chats")
    assert history.status_code == 200
    payload = history.json()
    assert len(payload) >= 1
    assert payload[0]["report"]["summary"] == "saved"


def test_chat_report_pdf_download(monkeypatch) -> None:
    async def _run(request):
        return AnalysisReport(
            summary="saved",
            stats=AnalysisStats(statement_count=1, ambiguity_count=0, conflict_count=0),
            statements=[RequirementStatement(id="R001", text=request.text, requirement_type="functional")],
            ambiguities=[],
            conflicts=[],
            improved_requirements=[_improved(request.text)],
        )

    monkeypatch.setattr("app.main.pipeline.run", _run)
    client.delete("/chats")

    response = client.post(
        "/analyze",
        json={
            "text": "The system should respond within 200 ms for 95 percent of requests.",
            "domain": "ecommerce",
        },
    )
    assert response.status_code == 200
    chat_id = response.headers.get("X-Chat-Id")
    assert chat_id

    pdf_response = client.get(f"/chats/{chat_id}/report.pdf")
    assert pdf_response.status_code == 200
    assert "application/pdf" in pdf_response.headers.get("content-type", "")


def test_analyze_with_chat_id_appends_and_updates_same_chat(monkeypatch) -> None:
    captured = {"texts": []}

    async def _run(request):
        captured["texts"].append(request.text)
        return AnalysisReport(
            summary="ok",
            stats=AnalysisStats(statement_count=1, ambiguity_count=0, conflict_count=0),
            statements=[RequirementStatement(id="R001", text=request.text, requirement_type="functional")],
            ambiguities=[],
            conflicts=[],
            improved_requirements=[_improved(request.text)],
        )

    monkeypatch.setattr("app.main.pipeline.run", _run)
    client.delete("/chats")

    first = client.post(
        "/analyze",
        json={
            "text": "The employee profile system shall support create and update operations for basic profile fields.",
            "domain": "hr",
        },
    )
    assert first.status_code == 200
    chat_id = first.headers.get("X-Chat-Id")
    assert chat_id

    second = client.post(
        "/analyze",
        data={
            "chat_id": chat_id,
            "text": "Users shall not edit salary grade, employment type, and compliance metadata.",
        },
    )
    assert second.status_code == 200
    assert second.headers.get("X-Chat-Id") == chat_id

    saved = client.get(f"/chats/{chat_id}")
    assert saved.status_code == 200
    payload = saved.json()
    assert "support create and update operations" in payload["input_text"]
    assert "shall not edit salary grade" in payload["input_text"]

    history = client.get("/chats")
    assert history.status_code == 200
    assert len(history.json()) == 1
