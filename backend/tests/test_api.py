"""API integration tests for BriefReady Stage 1 backend."""

import asyncio
import httpx
from app.main import app


def _request(method: str, path: str, **kwargs) -> httpx.Response:
    """Execute an ASGI request directly against the FastAPI app."""

    async def _send() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(_send())


def test_root_endpoint():
    response = _request("GET", "/")
    assert response.status_code == 200
    data = response.json()
    assert data["product"] == "BriefReady"
    assert data["team"] == "PromptForge"
    assert data["analysis_mode"] == "mock_stage_1"


def test_health_endpoint():
    response = _request("GET", "/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["analysis_mode"] == "mock_stage_1"


def test_analyze_canonical_website_request():
    sample = "Build a modern website quickly with an attractive design and contact form."
    response = _request("POST", "/api/analyze", json={"request_text": sample})
    assert response.status_code == 200
    data = response.json()

    assert data["original_request"] == sample
    assert data["is_mock"] is True
    assert data["analysis_mode"] == "mock_stage_1"

    confirmed_titles = [item["title"] for item in data["confirmed_requirements"]]
    assert "Website development" in confirmed_titles
    assert "Contact form" in confirmed_titles

    for item in data["confirmed_requirements"]:
        assert item["original_quote"].lower() in sample.lower()

    unclear_items = [item["requirement"] for item in data["unclear_requirements"]]
    assert any("Modern" in req for req in unclear_items)
    assert any("Attractive" in req for req in unclear_items)
    assert any("quickly" in req.lower() for req in unclear_items)

    missing_decisions = [item["missing_decision"] for item in data["missing_information"]]
    for expected in [
        "Number of pages",
        "Exact deadline",
        "Content provider",
        "Design references",
        "Contact form fields",
        "Acceptance criteria",
    ]:
        assert expected in missing_decisions

    brief = data["project_brief"]
    assert brief["timeline"] == "To be confirmed"
    assert brief["constraints"] == "To be confirmed"
    assert brief["responsibilities"] == "To be confirmed"
    assert brief["acceptance_criteria"] == "To be confirmed"
    assert len(data["deliverables_checklist"]) >= 4
    assert len(data["client_questions"]) >= 5


def test_analyze_rejects_empty_and_whitespace_requests():
    for bad_input in ["", "   ", "\n\t"]:
        response = _request("POST", "/api/analyze", json={"request_text": bad_input})
        assert response.status_code == 422


def test_analyze_rejects_overly_long_request():
    too_long = "a" * 5001
    response = _request("POST", "/api/analyze", json={"request_text": too_long})
    assert response.status_code == 422


def test_analyze_does_not_fabricate_confirmed_quotes():
    custom = "Need something nice soon."
    response = _request("POST", "/api/analyze", json={"request_text": custom})
    assert response.status_code == 200
    data = response.json()
    assert data["confirmed_requirements"] == []
    assert len(data["unclear_requirements"]) >= 1
    for item in data["unclear_requirements"]:
        assert item["original_wording"].lower() in custom.lower()
