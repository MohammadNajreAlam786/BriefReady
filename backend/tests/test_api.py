"""API integration and regression tests for BriefReady Stage 1 backend."""

import asyncio
import httpx
import pytest
from app.core.config import Settings, get_settings
from app.main import app


@pytest.fixture(autouse=True)
def _force_mock_provider_for_stage1_tests():
    """Keep Stage 1 deterministic mock tests isolated from local .env settings."""
    app.dependency_overrides[get_settings] = lambda: Settings(gemini_api_key="")
    yield
    app.dependency_overrides.clear()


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
        assert item["original_quote"] in sample

    unclear_items = [item["requirement"] for item in data["unclear_requirements"]]
    assert "Modern design" in unclear_items
    assert "Attractive design" in unclear_items
    assert "Unclear delivery timeline" in unclear_items

    missing_decisions = [item["missing_decision"] for item in data["missing_information"]]
    for expected in [
        "Number of pages",
        "Exact deadline",
        "Content provider",
        "Design references and UX expectations",
        "Contact form fields",
        "Acceptance criteria",
    ]:
        assert expected in missing_decisions

    brief = data["project_brief"]
    assert brief["project_objectives"] == "To be confirmed"
    assert brief["timeline"] == "To be confirmed"
    assert brief["constraints"] == "To be confirmed"
    assert brief["responsibilities"] == "To be confirmed"
    assert brief["acceptance_criteria"] == "To be confirmed"
    assert len(data["deliverables_checklist"]) >= 4
    assert len(data["client_questions"]) >= 5


def test_regression_long_restaurant_website_request_extracts_all_five_features():
    """Verify all five explicitly requested website features are extracted in Confirmed."""
    request_text = (
        "Build a modern website quickly with an attractive design, homepage, "
        "menu page, online table booking, mobile compatibility and contact form."
    )
    response = _request("POST", "/api/analyze", json={"request_text": request_text})
    assert response.status_code == 200
    data = response.json()

    confirmed_by_title = {
        item["title"]: item for item in data["confirmed_requirements"]
    }
    expected_confirmed = [
        "Website development",
        "Homepage",
        "Menu page",
        "Online table booking",
        "Mobile compatibility",
        "Contact form",
    ]
    for title in expected_confirmed:
        assert title in confirmed_by_title, f"Missing confirmed requirement: {title}"
        quote = confirmed_by_title[title]["original_quote"]
        assert quote in request_text, f"Quote '{quote}' must appear verbatim in request"

    # Vague terms must stay in Unclear and never leak into Confirmed
    confirmed_quotes_lower = {
        item["original_quote"].lower() for item in data["confirmed_requirements"]
    }
    for vague_word in ("modern", "attractive", "quickly"):
        assert vague_word not in confirmed_quotes_lower

    unclear_wordings_lower = " ".join(
        item["original_wording"].lower() for item in data["unclear_requirements"]
    )
    assert "modern" in unclear_wordings_lower
    assert "attractive" in unclear_wordings_lower
    assert "quickly" in unclear_wordings_lower
    for item in data["unclear_requirements"]:
        assert item["original_wording"] in request_text

    # No unsupported assumptions in generated project brief
    brief = data["project_brief"]
    required_brief_keys = {
        "project_overview",
        "project_objectives",
        "scope_of_work",
        "deliverables",
        "features",
        "constraints",
        "timeline",
        "responsibilities",
        "acceptance_criteria",
    }
    assert set(brief.keys()) == required_brief_keys

    assert brief["project_objectives"] == "To be confirmed"
    assert brief["constraints"] == "To be confirmed"
    assert brief["timeline"] == "To be confirmed"
    assert brief["responsibilities"] == "To be confirmed"
    assert brief["acceptance_criteria"] == "To be confirmed"

    brief_combined = " ".join(brief.values()).lower()
    forbidden_assumptions = [
        "react",
        "fastapi",
        "tailwind",
        "brand goals",
        "seo",
        "analytics",
        "codebase",
        "hosting",
    ]
    for assumption in forbidden_assumptions:
        assert assumption not in brief_combined

    # Frontend compatibility checks on checklist and questions
    assert len(data["deliverables_checklist"]) >= 4
    for chk in data["deliverables_checklist"]:
        assert {"id", "text", "completed"} <= set(chk.keys())

    assert len(data["client_questions"]) >= 5
    for q in data["client_questions"]:
        assert {"id", "question", "priority"} <= set(q.keys())
        assert q["priority"] in {"High", "Medium", "Low"}

    for section_key in (
        "confirmed_requirements",
        "unclear_requirements",
        "missing_information",
        "deliverables_checklist",
        "client_questions",
    ):
        ids = [entry["id"] for entry in data[section_key]]
        assert len(ids) == len(set(ids)), f"Duplicate IDs found in {section_key}: {ids}"


def test_regression_plain_five_feature_request_without_vague_adjectives():
    """Verify extraction works identically when vague modifiers are absent."""
    request_text = (
        "We need a website with a homepage, menu page, online table booking, "
        "mobile compatibility and contact form."
    )
    response = _request("POST", "/api/analyze", json={"request_text": request_text})
    assert response.status_code == 200
    data = response.json()

    confirmed_titles = {item["title"] for item in data["confirmed_requirements"]}
    assert {
        "Website development",
        "Homepage",
        "Menu page",
        "Online table booking",
        "Mobile compatibility",
        "Contact form",
    }.issubset(confirmed_titles)

    for item in data["confirmed_requirements"]:
        assert item["original_quote"] in request_text

    brief = data["project_brief"]
    assert brief["project_objectives"] == "To be confirmed"
    assert brief["constraints"] == "To be confirmed"
    assert brief["timeline"] == "To be confirmed"
    assert brief["responsibilities"] == "To be confirmed"
    assert brief["acceptance_criteria"] == "To be confirmed"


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
    assert len(data["unclear_requirements"]) >= 2
    for item in data["unclear_requirements"]:
        assert item["original_wording"] in custom

    brief = data["project_brief"]
    for field_value in brief.values():
        assert field_value == "To be confirmed"


def test_regression_no_duplicate_design_reference_missing_items():
    """Ensure Design references and UX expectations are merged into one distinct item."""
    request_text = (
        "Build a modern website quickly with an attractive design, homepage, "
        "menu page, online table booking, mobile compatibility and contact form."
    )
    response = _request("POST", "/api/analyze", json={"request_text": request_text})
    assert response.status_code == 200
    data = response.json()

    missing = data["missing_information"]
    decisions = [item["missing_decision"] for item in missing]
    ids = [item["id"] for item in missing]

    # Exactly one merged item covering design references and UX expectations
    design_items = [
        item
        for item in missing
        if "design reference" in item["missing_decision"].lower()
        or "ux" in item["missing_decision"].lower()
    ]
    assert len(design_items) == 1
    assert design_items[0]["missing_decision"] == "Design references and UX expectations"
    assert "ux" in design_items[0]["why_it_matters"].lower()
    assert "reference" in design_items[0]["suggested_clarification"].lower()
    assert "Design references" not in decisions

    # All other distinct missing-information categories remain present
    for expected_category in (
        "Number of pages",
        "Exact deadline",
        "Budget and constraints",
        "Content provider",
        "Contact form fields",
        "Booking workflow and rules",
        "Acceptance criteria",
    ):
        assert expected_category in decisions

    # Unique sequential IDs and no duplicate category names
    assert ids == [f"miss-{i}" for i in range(1, len(missing) + 1)]
    assert len(set(decisions)) == len(decisions)
