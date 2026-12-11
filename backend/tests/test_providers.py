"""Automated unit and integration tests for Stage 2.3 user-selectable Mock and Gemini providers.

All Gemini tests use mocked SDK clients and do not make live API calls.
"""

import asyncio
import json
import logging
from types import SimpleNamespace
import httpx
import pytest
from google.genai import errors as genai_errors
from app.api.routes import get_analysis_service
from app.core.config import Settings, get_settings
from app.core.logging import sanitize_fields, sanitize_text
from app.main import app
from app.schemas.analysis_draft import (
    AnalysisDraft,
    ChecklistItemDraft,
    ClientQuestionDraft,
    ConfirmedRequirementDraft,
    MissingInformationDraft,
    UnclearRequirementDraft,
)
from app.schemas.response import ProjectBrief
from app.services.analysis_service import AnalysisService
from app.services.grounding_validator import validate_and_normalize_draft
from app.services.providers.base import (
    EvidenceValidationError,
    ProviderConfigurationError,
    ProviderExecutionError,
    ProviderQuotaError,
    StructuredOutputParseError,
)
from app.services.providers.gemini_provider import GeminiAnalysisProvider
from app.services.providers.mock_provider import MockAnalysisProvider
from app.services.providers.provider_factory import create_analysis_provider
from app.services.rate_limiter import GeminiTrafficGuard

SAMPLE_REQUEST = (
    "Build a modern website quickly with a homepage, menu page, "
    "online table booking, mobile compatibility and contact form."
)


def _make_valid_draft() -> AnalysisDraft:
    return AnalysisDraft(
        confirmed_requirements=[
            ConfirmedRequirementDraft(
                title="Website development",
                explanation="The client requested a website.",
                original_quote="website",
            ),
            ConfirmedRequirementDraft(
                title="Homepage",
                explanation="A homepage is explicitly requested.",
                original_quote="homepage",
            ),
            ConfirmedRequirementDraft(
                title="Contact form",
                explanation="A contact form is explicitly requested.",
                original_quote="contact form",
            ),
        ],
        unclear_requirements=[
            UnclearRequirementDraft(
                requirement="Modern design",
                original_wording="modern",
                why_clarification_needed="Visual references are needed to define 'modern'.",
            ),
            UnclearRequirementDraft(
                requirement="Unclear timeline",
                original_wording="quickly",
                why_clarification_needed="Target launch date is not specified.",
            ),
        ],
        missing_information=[
            MissingInformationDraft(
                missing_decision="Exact deadline",
                why_it_matters="Schedule drives scope planning.",
                suggested_clarification="What is your target launch date?",
            ),
            MissingInformationDraft(
                missing_decision="Design references and UX expectations",
                why_it_matters="Visual examples align layout expectations.",
                suggested_clarification="Can you share 2-3 reference websites?",
            ),
        ],
        project_brief=ProjectBrief(
            project_overview="Website development with homepage and contact form.",
            project_objectives="To be confirmed",
            scope_of_work="Confirmed items: website, homepage, contact form.",
            deliverables="Website, homepage, contact form",
            features="- Website\n- Homepage\n- Contact form",
            constraints="To be confirmed",
            timeline="To be confirmed",
            responsibilities="To be confirmed",
            acceptance_criteria="To be confirmed",
        ),
        deliverables_checklist=[
            ChecklistItemDraft(text="Confirm complete page list"),
            ChecklistItemDraft(text="Collect contact form fields"),
        ],
        client_questions=[
            ClientQuestionDraft(question="What is the launch deadline?", priority="High"),
            ClientQuestionDraft(question="Who will provide copy and images?", priority="Medium"),
        ],
    )


def _asgi_request(method: str, path: str, **kwargs) -> httpx.Response:
    async def _send() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(_send())


class _FakeGeminiModels:
    def __init__(self, result=None, exc: Exception | None = None):
        self._result = result
        self._exc = exc
        self.calls: list[dict] = []

    async def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        if self._exc is not None:
            raise self._exc
        return self._result


class _FakeGeminiClient:
    def __init__(self, result=None, exc: Exception | None = None):
        self.aio = SimpleNamespace(models=_FakeGeminiModels(result=result, exc=exc))


def test_provider_factory_supports_only_mock_and_gemini():
    settings = Settings(gemini_api_key="AIza-test", gemini_model="gemini-3.1-flash-lite")

    assert isinstance(create_analysis_provider(None, settings), MockAnalysisProvider)
    assert isinstance(create_analysis_provider("mock", settings), MockAnalysisProvider)
    assert isinstance(create_analysis_provider("gemini", settings), GeminiAnalysisProvider)

    for unsupported in ("openai", "anthropic", "unknown", ""):
        with pytest.raises(ProviderConfigurationError):
            create_analysis_provider(unsupported if unsupported != "" else "invalid", settings)


def test_health_endpoint_reports_mock_and_gemini_availability_without_secrets():
    unconfigured_settings = Settings(gemini_api_key="", gemini_model="gemini-3.1-flash-lite")
    configured_settings = Settings(
        gemini_api_key="AIza-secret-gemini-key",
        gemini_model="gemini-3.1-flash-lite",
    )

    try:
        app.dependency_overrides[get_settings] = lambda: unconfigured_settings
        h1 = _asgi_request("GET", "/api/health").json()
        assert h1["status"] == "ok"
        assert h1["default_provider"] == "mock"
        assert h1["providers"]["mock"]["available"] is True
        assert h1["providers"]["mock"]["status"] == "available"
        assert h1["providers"]["mock"]["is_mock"] is True
        assert h1["providers"]["gemini"]["available"] is False
        assert h1["providers"]["gemini"]["configured"] is False
        assert h1["providers"]["gemini"]["status"] == "unavailable"
        assert h1["providers"]["gemini"]["is_mock"] is False

        app.dependency_overrides[get_settings] = lambda: configured_settings
        h2 = _asgi_request("GET", "/api/health").json()
        assert h2["default_provider"] == "mock"
        assert h2["providers"]["mock"]["available"] is True
        assert h2["providers"]["gemini"]["available"] is True
        assert h2["providers"]["gemini"]["configured"] is True
        assert h2["providers"]["gemini"]["status"] == "configured"
        assert "AIza-secret-gemini-key" not in json.dumps(h2)
    finally:
        app.dependency_overrides.clear()


def test_omitted_provider_defaults_to_mock_and_invalid_providers_are_rejected():
    gemini_settings = Settings(
        gemini_api_key="AIza-secret-gemini-key",
        gemini_model="gemini-3.1-flash-lite",
    )

    try:
        app.dependency_overrides[get_settings] = lambda: gemini_settings

        # Legacy request without provider field defaults to mock
        resp_default = _asgi_request("POST", "/api/analyze", json={"request_text": SAMPLE_REQUEST})
        assert resp_default.status_code == 200
        d_default = resp_default.json()
        assert d_default["is_mock"] is True
        assert d_default["analysis_mode"] == "mock_stage_1"

        # Explicit mock provider
        resp_mock = _asgi_request(
            "POST",
            "/api/analyze",
            json={"request_text": SAMPLE_REQUEST, "provider": "mock"},
        )
        assert resp_mock.status_code == 200
        assert resp_mock.json()["is_mock"] is True

        # Unsupported providers (including removed openai) must be rejected with 422
        for bad_provider in ("openai", "gpt", "invalid", ""):
            resp_bad = _asgi_request(
                "POST",
                "/api/analyze",
                json={"request_text": SAMPLE_REQUEST, "provider": bad_provider},
            )
            assert resp_bad.status_code == 422
    finally:
        app.dependency_overrides.clear()


def test_per_request_selection_routes_only_to_chosen_adapter(monkeypatch):
    draft = _make_valid_draft()
    fake_gemini_client = _FakeGeminiClient(
        result=SimpleNamespace(
            prompt_feedback=None,
            candidates=[SimpleNamespace(finish_reason="STOP")],
            parsed=draft,
            text=None,
        )
    )
    gemini_settings = Settings(
        gemini_api_key="AIza-secret-gemini-key",
        gemini_model="gemini-3.1-flash-lite",
    )

    mock_calls = 0
    gemini_calls = 0

    original_mock_generate = MockAnalysisProvider.generate_draft
    original_gemini_generate = GeminiAnalysisProvider.generate_draft

    async def tracked_mock_generate(self, request_text: str):
        nonlocal mock_calls
        mock_calls += 1
        return await original_mock_generate(self, request_text)

    async def tracked_gemini_generate(self, request_text: str):
        nonlocal gemini_calls
        gemini_calls += 1
        self._client = fake_gemini_client
        return await original_gemini_generate(self, request_text)

    monkeypatch.setattr(MockAnalysisProvider, "generate_draft", tracked_mock_generate)
    monkeypatch.setattr(GeminiAnalysisProvider, "generate_draft", tracked_gemini_generate)

    try:
        app.dependency_overrides[get_settings] = lambda: gemini_settings

        r_mock = _asgi_request(
            "POST",
            "/api/analyze",
            json={"request_text": SAMPLE_REQUEST, "provider": "mock"},
        )
        assert r_mock.status_code == 200
        assert mock_calls == 1
        assert gemini_calls == 0
        d_mock = r_mock.json()
        assert d_mock["is_mock"] is True

        r_gemini = _asgi_request(
            "POST",
            "/api/analyze",
            json={"request_text": SAMPLE_REQUEST, "provider": "gemini"},
        )
        assert r_gemini.status_code == 200
        assert mock_calls == 1
        assert gemini_calls == 1
        d_gemini = r_gemini.json()
        assert d_gemini["is_mock"] is False
        assert d_gemini["analysis_mode"] == "gemini"
    finally:
        app.dependency_overrides.clear()

    # Both providers return the exact same API schema structure
    assert set(d_mock.keys()) == set(d_gemini.keys())
    assert set(d_mock["project_brief"].keys()) == set(d_gemini["project_brief"].keys())
    assert [c["id"] for c in d_gemini["confirmed_requirements"]] == ["conf-1", "conf-2", "conf-3"]
    assert [u["id"] for u in d_gemini["unclear_requirements"]] == ["unc-1", "unc-2"]
    assert [m["id"] for m in d_gemini["missing_information"]] == ["miss-1", "miss-2"]


def test_missing_gemini_key_fails_without_mock_fallback_and_mock_stays_available():
    no_gemini_settings = Settings(gemini_api_key="", gemini_model="gemini-3.1-flash-lite")

    try:
        app.dependency_overrides[get_settings] = lambda: no_gemini_settings

        resp_gemini = _asgi_request(
            "POST",
            "/api/analyze",
            json={"request_text": SAMPLE_REQUEST, "provider": "gemini"},
        )
        assert resp_gemini.status_code == 503
        assert "GEMINI_API_KEY" in resp_gemini.json()["detail"]
        assert "confirmed_requirements" not in resp_gemini.json()

        # Mock remains available even when Gemini is unavailable
        resp_mock = _asgi_request(
            "POST",
            "/api/analyze",
            json={"request_text": SAMPLE_REQUEST, "provider": "mock"},
        )
        assert resp_mock.status_code == 200
        assert resp_mock.json()["is_mock"] is True
    finally:
        app.dependency_overrides.clear()


def test_grounding_validator_runs_for_both_providers_and_rejects_bad_evidence():
    bad_quote_draft = _make_valid_draft()
    bad_quote_draft.confirmed_requirements.append(
        ConfirmedRequirementDraft(
            title="Payment integration",
            explanation="Payment checkout.",
            original_quote="stripe checkout",
        )
    )
    with pytest.raises(EvidenceValidationError):
        validate_and_normalize_draft(bad_quote_draft, SAMPLE_REQUEST, "mock", True)
    with pytest.raises(EvidenceValidationError):
        validate_and_normalize_draft(bad_quote_draft, SAMPLE_REQUEST, "gemini", False)

    vague_confirmed_draft = _make_valid_draft()
    vague_confirmed_draft.confirmed_requirements.append(
        ConfirmedRequirementDraft(
            title="Modern design",
            explanation="Modern look.",
            original_quote="modern",
        )
    )
    with pytest.raises(EvidenceValidationError):
        validate_and_normalize_draft(vague_confirmed_draft, SAMPLE_REQUEST, "gemini", False)


def test_grounding_validator_forces_unsupported_brief_fields_to_to_be_confirmed():
    minimal_request = "Build a website with a contact form."
    hallucinated_brief_draft = AnalysisDraft(
        confirmed_requirements=[
            ConfirmedRequirementDraft(
                title="Website development",
                explanation="Website requested.",
                original_quote="website",
            ),
            ConfirmedRequirementDraft(
                title="Contact form",
                explanation="Contact form requested.",
                original_quote="contact form",
            ),
        ],
        unclear_requirements=[],
        missing_information=[
            MissingInformationDraft(
                missing_decision="Exact deadline",
                why_it_matters="Timeline is needed.",
                suggested_clarification="When do you need it launched?",
            )
        ],
        project_brief=ProjectBrief(
            project_overview="Build a React and FastAPI website with contact form.",
            project_objectives="Increase brand conversion by 40%.",
            scope_of_work="Website with contact form.",
            deliverables="Website and contact form",
            features="- Website\n- Contact form",
            constraints="Maximum budget of $5,000.",
            timeline="Launch within 3 weeks.",
            responsibilities="Client will provide copy and hosting.",
            acceptance_criteria="All pages pass Lighthouse 95+ sign-off.",
        ),
        deliverables_checklist=[ChecklistItemDraft(text="Confirm deadline")],
        client_questions=[ClientQuestionDraft(question="What is your deadline?", priority="High")],
    )

    result = validate_and_normalize_draft(
        hallucinated_brief_draft, minimal_request, "gemini", False
    )
    brief = result.project_brief
    assert brief.project_overview == "To be confirmed"
    assert brief.project_objectives == "To be confirmed"
    assert brief.constraints == "To be confirmed"
    assert brief.timeline == "To be confirmed"
    assert brief.responsibilities == "To be confirmed"
    assert brief.acceptance_criteria == "To be confirmed"
    assert brief.scope_of_work == "Website with contact form."


@pytest.mark.parametrize(
    ("exc_factory", "expected_http"),
    [
        (lambda: asyncio.TimeoutError(), 502),
        (lambda: genai_errors.APIError(401, {"error": {"message": "bad key AIza-secret-gemini-key"}}), 502),
        (lambda: genai_errors.APIError(429, {"error": {"message": "quota exceeded"}}), 429),
        (lambda: genai_errors.APIError(503, {"error": {"message": "unavailable"}}), 502),
        (lambda: OSError("network unreachable"), 502),
    ],
)
def test_gemini_errors_never_leak_secrets_or_fallback_to_mock(exc_factory, expected_http):
    settings = Settings(
        gemini_api_key="AIza-secret-gemini-key",
        gemini_model="gemini-3.1-flash-lite",
    )
    provider = GeminiAnalysisProvider(
        settings=settings,
        client=_FakeGeminiClient(exc=exc_factory()),
    )
    try:
        app.dependency_overrides[get_analysis_service] = lambda: AnalysisService(
            settings=settings, provider=provider, traffic_guard=GeminiTrafficGuard()
        )
        resp = _asgi_request(
            "POST",
            "/api/analyze",
            json={"request_text": SAMPLE_REQUEST, "provider": "gemini"},
        )
        assert resp.status_code == expected_http
        detail = resp.json()["detail"]
        assert "AIza-secret-gemini-key" not in detail
        assert "confirmed_requirements" not in resp.json()
    finally:
        app.dependency_overrides.clear()


def test_public_rate_limit_protects_gemini_while_mock_stays_unthrottled():
    draft = _make_valid_draft()
    settings = Settings(
        gemini_api_key="AIza-secret-gemini-key",
        gemini_model="gemini-3.1-flash-lite",
    )
    fake_client = _FakeGeminiClient(
        result=SimpleNamespace(
            prompt_feedback=None,
            candidates=[SimpleNamespace(finish_reason="STOP")],
            parsed=draft,
            text=None,
        )
    )
    guard = GeminiTrafficGuard(max_concurrent=2, max_requests=1, window_seconds=60)
    provider = GeminiAnalysisProvider(settings=settings, client=fake_client)
    service = AnalysisService(settings=settings, provider=provider, traffic_guard=guard)

    # First Gemini request succeeds
    res1 = asyncio.run(service.analyze_request(SAMPLE_REQUEST, provider_name="gemini"))
    assert res1.is_mock is False
    assert len(fake_client.aio.models.calls) == 1

    # Second Gemini request within window is rejected BEFORE calling Gemini SDK
    with pytest.raises(ProviderQuotaError, match="rate limit reached"):
        asyncio.run(service.analyze_request(SAMPLE_REQUEST, provider_name="gemini"))
    assert len(fake_client.aio.models.calls) == 1

    # Mock requests bypass Gemini traffic guard and continue working
    mock_service = AnalysisService(settings=settings, traffic_guard=guard)
    res_mock = asyncio.run(mock_service.analyze_request(SAMPLE_REQUEST, provider_name="mock"))
    assert res_mock.is_mock is True


def test_gemini_blocked_incomplete_and_invalid_json_handling():
    settings = Settings(
        gemini_api_key="AIza-secret-gemini-key",
        gemini_model="gemini-3.1-flash-lite",
    )

    blocked_prompt_resp = SimpleNamespace(
        prompt_feedback=SimpleNamespace(block_reason="SAFETY"),
        candidates=[],
        parsed=None,
        text=None,
    )
    with pytest.raises(ProviderExecutionError, match="blocked"):
        asyncio.run(
            GeminiAnalysisProvider(
                settings=settings, client=_FakeGeminiClient(result=blocked_prompt_resp)
            ).generate_draft(SAMPLE_REQUEST)
        )

    incomplete_resp = SimpleNamespace(
        prompt_feedback=None,
        candidates=[SimpleNamespace(finish_reason="MAX_TOKENS")],
        parsed=None,
        text=None,
    )
    with pytest.raises(ProviderExecutionError, match="incomplete"):
        asyncio.run(
            GeminiAnalysisProvider(
                settings=settings, client=_FakeGeminiClient(result=incomplete_resp)
            ).generate_draft(SAMPLE_REQUEST)
        )

    invalid_json_resp = SimpleNamespace(
        prompt_feedback=None,
        candidates=[SimpleNamespace(finish_reason="STOP")],
        parsed=None,
        text="{not valid json",
    )
    with pytest.raises(StructuredOutputParseError, match="invalid structured JSON"):
        asyncio.run(
            GeminiAnalysisProvider(
                settings=settings, client=_FakeGeminiClient(result=invalid_json_resp)
            ).generate_draft(SAMPLE_REQUEST)
        )


def test_logging_redacts_secrets_and_logs_gemini_diagnostics_safely(caplog):
    caplog.set_level(logging.INFO, logger="briefready")
    raw_msg = "Failed with key AIzaSySecretGeminiToken999 Bearer eyJhbGciOiJIUzI1NiJ9"
    sanitized = sanitize_text(raw_msg)
    assert "AIzaSySecretGeminiToken999" not in sanitized
    assert "eyJhbGciOiJIUzI1NiJ9" not in sanitized
    assert "[REDACTED]" in sanitized

    fields = sanitize_fields(
        {
            "api_key": "AIzaSySecretGeminiToken999",
            "authorization": "Bearer secret-token",
            "x-goog-api-key": "secret",
            "model": "gemini-3.1-flash-lite",
            "http_status": 503,
        }
    )
    assert fields["api_key"] == "[REDACTED]"
    assert fields["authorization"] == "[REDACTED]"
    assert fields["x-goog-api-key"] == "[REDACTED]"

    settings = Settings(
        gemini_api_key="AIza-secret-gemini-key-should-never-log",
        gemini_model="gemini-3.1-flash-lite",
    )
    exc = genai_errors.APIError(
        503,
        {
            "error": {
                "code": 503,
                "status": "UNAVAILABLE",
                "message": "Model overloaded for key AIza-secret-gemini-key-should-never-log",
            }
        },
    )
    provider = GeminiAnalysisProvider(settings=settings, client=_FakeGeminiClient(exc=exc))

    try:
        app.dependency_overrides[get_analysis_service] = lambda: AnalysisService(
            settings=settings, provider=provider, traffic_guard=GeminiTrafficGuard()
        )
        resp = _asgi_request(
            "POST",
            "/api/analyze",
            json={"request_text": SAMPLE_REQUEST, "provider": "gemini"},
        )
    finally:
        app.dependency_overrides.clear()

    assert resp.status_code == 502
    assert "AIza-secret-gemini-key" not in resp.json()["detail"]

    events = [json.loads(rec.message) for rec in caplog.records if rec.name.startswith("briefready")]
    assert any(e.get("event") == "gemini_api_error" and e.get("http_status") == 503 for e in events)
    assert "AIza-secret-gemini-key" not in json.dumps(events)
