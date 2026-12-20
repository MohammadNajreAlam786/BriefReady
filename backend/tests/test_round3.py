"""Automated tests for BriefReady Round 3 features:
1. Smart Scope-Change Detection
2. Multilingual Requirement Analysis
3. Project-Specific Brief Templates

All Gemini tests use mocked SDK clients and never make real external API calls.
"""

import asyncio
from types import SimpleNamespace
import httpx
from app.core.config import Settings, get_settings
from app.main import app
from app.schemas.analysis_draft import (
    AddedChangeDraft,
    AnalysisDraft,
    ChecklistItemDraft,
    ClientQuestionDraft,
    ConfirmedRequirementDraft,
    MissingInformationDraft,
    ScopeCompareDraft,
    TemplateFieldDraft,
    UnclearRequirementDraft,
)
from app.schemas.response import ProjectBrief
from app.services.grounding_validator import validate_and_normalize_draft
from app.services.providers.gemini_provider import GeminiAnalysisProvider


def _asgi_request(method: str, path: str, json: dict | None = None) -> httpx.Response:
    async def _call() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://testserver"
        ) as client:
            return await client.request(method, path, json=json)

    return asyncio.run(_call())


class _FakeAsyncModels:
    def __init__(self, result=None, error=None) -> None:
        self._result = result
        self._error = error

    async def generate_content(self, **_kwargs):
        if self._error is not None:
            raise self._error
        return self._result


class _FakeGeminiClient:
    def __init__(self, result=None, error=None) -> None:
        self.aio = SimpleNamespace(
            models=_FakeAsyncModels(result=result, error=error)
        )


# ---------------------------------------------------------------------------
# 1. Smart Scope-Change Detection Tests
# ---------------------------------------------------------------------------


def test_scope_compare_detects_added_modified_and_removed_requirements():
    original = (
        "Build a website in 4 weeks with a homepage, menu page, "
        "user login and contact form."
    )
    updated = (
        "Build a website in 2 weeks with a homepage, menu page, "
        "payment integration and contact form with name, email and phone."
    )

    resp = _asgi_request(
        "POST",
        "/api/scope/compare",
        json={
            "original_request": original,
            "updated_request": updated,
            "provider": "mock",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["no_changes_detected"] is False

    added_titles = {item["title"] for item in data["added_requirements"]}
    modified_titles = {item["title"] for item in data["modified_requirements"]}
    removed_titles = {item["title"] for item in data["removed_requirements"]}

    assert "Payment integration" in added_titles
    assert "User authentication" in removed_titles
    assert any(t in modified_titles for t in ("Project timeline", "Contact form"))

    for item in data["added_requirements"]:
        assert item["id"].startswith("add-")
        assert item["evidence_quote"] in updated
    for item in data["modified_requirements"]:
        assert item["id"].startswith("mod-")
        assert item["original_evidence_quote"] in original
        assert item["updated_evidence_quote"] in updated
    for item in data["removed_requirements"]:
        assert item["id"].startswith("rem-")
        assert item["evidence_quote"] in original


def test_scope_compare_identical_requests_returns_no_changes_and_skips_gemini_call(monkeypatch):
    req = "Build a modern website with a contact form and menu page."
    called = False

    async def fail_if_called(*_args, **_kwargs):
        nonlocal called
        called = True
        raise AssertionError("Gemini should not be called for identical requests.")

    monkeypatch.setattr(GeminiAnalysisProvider, "generate_scope_draft", fail_if_called)
    app.dependency_overrides[get_settings] = lambda: Settings(
        gemini_api_key="fake-gemini-key", gemini_model="gemini-3.1-flash-lite"
    )
    try:
        resp = _asgi_request(
            "POST",
            "/api/scope/compare",
            json={
                "original_request": req,
                "updated_request": "  Build a modern website   with a contact form and menu page. ",
                "provider": "gemini",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert resp.status_code == 200
    assert called is False
    data = resp.json()
    assert data["no_changes_detected"] is True
    assert data["summary"]["overall_impact"] == "None"
    assert data["summary"]["added_count"] == 0
    assert data["summary"]["modified_count"] == 0
    assert data["summary"]["removed_count"] == 0


def test_scope_compare_rejects_empty_requests():
    resp = _asgi_request(
        "POST",
        "/api/scope/compare",
        json={
            "original_request": "   ",
            "updated_request": "Build a website with contact form.",
        },
    )
    assert resp.status_code == 422


def test_scope_compare_does_not_classify_pure_paraphrase_as_modification():
    original = "Build a website with a contact form."
    updated = "Build a web site with an inquiry form."

    resp = _asgi_request(
        "POST",
        "/api/scope/compare",
        json={
            "original_request": original,
            "updated_request": updated,
            "provider": "mock",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["added_requirements"]) == 0
    assert len(data["modified_requirements"]) == 0
    assert len(data["removed_requirements"]) == 0


def test_scope_compare_flags_uncertain_change_when_vague_wording_changes():
    original = "Build a restaurant website with a menu page and contact form."
    updated = "Build a restaurant website quickly with a menu page and contact form."

    resp = _asgi_request(
        "POST",
        "/api/scope/compare",
        json={
            "original_request": original,
            "updated_request": updated,
            "provider": "mock",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["uncertain_changes"]) >= 1
    assert data["uncertain_changes"][0]["id"].startswith("unc-chg-")
    assert data["uncertain_changes"][0]["updated_evidence_quote"] == "quickly"


def test_scope_compare_gemini_rejects_ungrounded_evidence_without_mock_fallback(monkeypatch):
    bad_scope_draft = ScopeCompareDraft(
        added_requirements=[
            AddedChangeDraft(
                title="GraphQL API",
                updated_text="Client added GraphQL.",
                reason="Added GraphQL.",
                evidence_quote="nonexistent phrase not in updated request",
                priority="High",
                status="Confirmed",
            )
        ]
    )
    fake_client = _FakeGeminiClient(
        result=SimpleNamespace(
            prompt_feedback=None,
            candidates=[SimpleNamespace(finish_reason="STOP")],
            parsed=bad_scope_draft,
            text=None,
        )
    )
    monkeypatch.setattr(GeminiAnalysisProvider, "_get_client", lambda self: fake_client)
    app.dependency_overrides[get_settings] = lambda: Settings(
        gemini_api_key="fake-gemini-key", gemini_model="gemini-3.1-flash-lite"
    )
    try:
        resp = _asgi_request(
            "POST",
            "/api/scope/compare",
            json={
                "original_request": "Build a website with homepage.",
                "updated_request": "Build a website with homepage and contact form.",
                "provider": "gemini",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert resp.status_code == 502


# ---------------------------------------------------------------------------
# 2. Multilingual Requirement Analysis Tests
# ---------------------------------------------------------------------------


def test_multilingual_english_hindi_telugu_spanish_french_and_mixed_requests():
    cases = [
        (
            "Build a modern website quickly with a contact form.",
            "auto",
            "en",
            "en",
            False,
            "contact form",
        ),
        (
            "मुझे एक आधुनिक वेबसाइट और संपर्क फ़ॉर्म जल्दी चाहिए।",
            "auto",
            "original",
            "hi",
            False,
            "वेबसाइट",
        ),
        (
            "నాకు ఆధునిక వెబ్‌సైట్ మరియు కాంటాక్ట్ ఫారమ్ త్వరగా కావాలి.",
            "auto",
            "original",
            "te",
            False,
            "వెబ్‌సైట్",
        ),
        (
            "Necesito un sitio web moderno con formulario de contacto rápido.",
            "auto",
            "original",
            "es",
            False,
            "sitio web",
        ),
        (
            "Nous voulons un site web moderne avec formulaire de contact rapide.",
            "auto",
            "original",
            "fr",
            False,
            "site web",
        ),
        (
            "मुझे restaurant website with online booking और contact form जल्दी चाहिए।",
            "auto",
            "en",
            "hi",
            True,
            "online booking",
        ),
    ]

    for req_text, in_lang, out_lang, expected_det, expected_mixed, expected_quote in cases:
        resp = _asgi_request(
            "POST",
            "/api/analyze",
            json={
                "request_text": req_text,
                "provider": "mock",
                "input_language": in_lang,
                "output_language": out_lang,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        meta = data["language_metadata"]
        assert meta["detected_language"] == expected_det
        assert meta["is_mixed_language"] is expected_mixed
        expected_out = expected_det if out_lang == "original" else out_lang
        assert meta["output_language"] == expected_out

        # Every confirmed quote must stay verbatim in the source request (never translated)
        quotes = [c["original_quote"] for c in data["confirmed_requirements"]]
        assert len(quotes) >= 1
        assert all(q in req_text for q in quotes)
        assert any(expected_quote in q for q in quotes)


def test_multilingual_output_language_switching_preserves_verbatim_source_quotes():
    hindi_req = "मुझे एक आधुनिक वेबसाइट और संपर्क फ़ॉर्म जल्दी चाहिए।"

    resp_en = _asgi_request(
        "POST",
        "/api/analyze",
        json={
            "request_text": hindi_req,
            "provider": "mock",
            "input_language": "auto",
            "output_language": "en",
        },
    )
    resp_orig = _asgi_request(
        "POST",
        "/api/analyze",
        json={
            "request_text": hindi_req,
            "provider": "mock",
            "input_language": "auto",
            "output_language": "original",
        },
    )
    assert resp_en.status_code == 200
    assert resp_orig.status_code == 200

    d_en = resp_en.json()
    d_orig = resp_orig.json()
    assert d_en["language_metadata"]["output_language"] == "en"
    assert d_orig["language_metadata"]["output_language"] == "hi"
    assert d_orig["project_brief"]["timeline"] != d_en["project_brief"]["timeline"]
    assert "To be confirmed" in d_en["project_brief"]["timeline"]
    assert "To be confirmed" in d_orig["project_brief"]["timeline"]

    # Both outputs must keep exact untranslated Hindi substrings as quotes
    for payload in (d_en, d_orig):
        for c in payload["confirmed_requirements"]:
            assert c["original_quote"] in hindi_req


def test_multilingual_rejects_invalid_language_code():
    resp = _asgi_request(
        "POST",
        "/api/analyze",
        json={
            "request_text": "Build a modern website with a contact form.",
            "input_language": "xx",
        },
    )
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# 3. Project-Specific Brief Templates Tests
# ---------------------------------------------------------------------------


def test_templates_endpoint_returns_all_four_categories_with_expected_fields():
    resp = _asgi_request("GET", "/api/templates")
    assert resp.status_code == 200
    templates = {item["id"]: item for item in resp.json()["templates"]}
    assert set(templates.keys()) == {"website", "mobile", "ecommerce", "ai_ml"}
    assert len(templates["website"]["fields"]) == 13
    assert len(templates["mobile"]["fields"]) == 14
    assert len(templates["ecommerce"]["fields"]) == 15
    assert len(templates["ai_ml"]["fields"]) == 15


def test_template_auto_suggestion_and_manual_override_across_all_categories():
    samples = [
        (
            "Build a website with a homepage, menu page and contact form.",
            "website",
            "required_pages",
        ),
        (
            "Build a mobile application for iOS and Android with user login and push notifications.",
            "mobile",
            "target_platform",
        ),
        (
            "Build an e-commerce online store with product catalog, shopping cart, checkout and Stripe payment integration.",
            "ecommerce",
            "cart_and_checkout",
        ),
        (
            "Build an AI/ML chatbot and classification model using our CSV dataset and REST API.",
            "ai_ml",
            "ai_ml_functionality",
        ),
    ]

    for text, expected_cat, expected_key in samples:
        resp = _asgi_request(
            "POST",
            "/api/analyze",
            json={"request_text": text, "provider": "mock", "project_type": "auto"},
        )
        assert resp.status_code == 200
        tpl = resp.json()["template_analysis"]
        assert tpl["selected_template"] == expected_cat
        assert tpl["suggested_template"] == expected_cat
        field_map = {f["key"]: f for f in tpl["fields"]}
        assert expected_key in field_map
        assert field_map["budget"]["value"] == "To be confirmed"
        assert field_map["budget"]["status"] == "To be confirmed"

    # Manual override: request suggests website, user overrides to mobile
    override_resp = _asgi_request(
        "POST",
        "/api/analyze",
        json={
            "request_text": "Build a restaurant website with homepage and contact form.",
            "provider": "mock",
            "project_type": "mobile",
        },
    )
    assert override_resp.status_code == 200
    override_tpl = override_resp.json()["template_analysis"]
    assert override_tpl["suggested_template"] == "website"
    assert override_tpl["selected_template"] == "mobile"
    assert len(override_tpl["fields"]) == 14


def test_grounding_sanitizes_ungrounded_template_fields_from_ai():
    request_text = "Build an AI chatbot with an API."
    draft = AnalysisDraft(
        confirmed_requirements=[
            ConfirmedRequirementDraft(
                title="AI chatbot",
                explanation="Requested an AI chatbot.",
                original_quote="AI chatbot",
            )
        ],
        unclear_requirements=[],
        missing_information=[
            MissingInformationDraft(
                missing_decision="Evaluation metrics",
                why_it_matters="Needed for quality measurement.",
                suggested_clarification="What accuracy or latency metric is required?",
            )
        ],
        project_brief=ProjectBrief(
            project_overview="Build an AI chatbot with an API.",
            project_objectives="To be confirmed",
            scope_of_work="AI chatbot and API",
            deliverables="AI chatbot",
            features="AI chatbot",
            constraints="To be confirmed",
            timeline="To be confirmed",
            responsibilities="To be confirmed",
            acceptance_criteria="To be confirmed",
        ),
        deliverables_checklist=[ChecklistItemDraft(text="Confirm dataset source")],
        client_questions=[
            ClientQuestionDraft(question="What training dataset is available?", priority="High")
        ],
        template_fields=[
            TemplateFieldDraft(key="model_requirements", value="Use PyTorch and Docker on AWS", status="Confirmed"),
            TemplateFieldDraft(key="budget", value="$50,000 fixed budget", status="Confirmed"),
            TemplateFieldDraft(key="timeline", value="Launch in 6 weeks", status="Confirmed"),
        ],
    )

    normalized = validate_and_normalize_draft(
        draft=draft,
        original_request=request_text,
        provider_name="gemini",
        is_mock=False,
        project_type="ai_ml",
    )
    fields = {f.key: f for f in normalized.template_analysis.fields}
    assert fields["model_requirements"].value == "To be confirmed"
    assert fields["model_requirements"].status == "To be confirmed"
    assert fields["budget"].value == "To be confirmed"
    assert fields["timeline"].value == "To be confirmed"


def test_gemini_happy_path_supports_multilingual_template_and_scope_compare(monkeypatch):
    req = "मुझे restaurant website with contact form जल्दी चाहिए।"
    ai_draft = AnalysisDraft(
        confirmed_requirements=[
            ConfirmedRequirementDraft(
                title="वेबसाइट विकास",
                explanation="ग्राहक ने वेबसाइट मांगी है।",
                original_quote="restaurant website",
            ),
            ConfirmedRequirementDraft(
                title="संपर्क फ़ॉर्म",
                explanation="संपर्क फ़ॉर्म शामिल है।",
                original_quote="contact form",
            ),
        ],
        unclear_requirements=[
            UnclearRequirementDraft(
                requirement="समय-सीमा स्पष्ट नहीं",
                original_wording="जल्दी",
                why_clarification_needed="सटीक तिथि आवश्यक है।",
            )
        ],
        missing_information=[
            MissingInformationDraft(
                missing_decision="लॉन्च तिथि",
                why_it_matters="समय सारणी के लिए आवश्यक है।",
                suggested_clarification="अंतिम तिथि क्या है?",
            )
        ],
        project_brief=ProjectBrief(
            project_overview="रेस्टोरेंट वेबसाइट और संपर्क फ़ॉर्म",
            project_objectives="To be confirmed",
            scope_of_work="restaurant website, contact form",
            deliverables="restaurant website",
            features="contact form",
            constraints="To be confirmed",
            timeline="To be confirmed",
            responsibilities="To be confirmed",
            acceptance_criteria="To be confirmed",
        ),
        deliverables_checklist=[ChecklistItemDraft(text="अंतिम तिथि तय करें")],
        client_questions=[
            ClientQuestionDraft(question="लॉन्च तिथि क्या है?", priority="High")
        ],
        template_fields=[
            TemplateFieldDraft(
                key="project_overview",
                value="रेस्टोरेंट वेबसाइट और संपर्क फ़ॉर्म",
                status="Confirmed",
            )
        ],
    )
    fake_analyze_client = _FakeGeminiClient(
        result=SimpleNamespace(
            prompt_feedback=None,
            candidates=[SimpleNamespace(finish_reason="STOP")],
            parsed=ai_draft,
            text=None,
        )
    )
    monkeypatch.setattr(
        GeminiAnalysisProvider, "_get_client", lambda self: fake_analyze_client
    )
    app.dependency_overrides[get_settings] = lambda: Settings(
        gemini_api_key="fake-gemini-key", gemini_model="gemini-3.1-flash-lite"
    )
    try:
        r1 = _asgi_request(
            "POST",
            "/api/analyze",
            json={
                "request_text": req,
                "provider": "gemini",
                "input_language": "auto",
                "output_language": "original",
                "project_type": "website",
            },
        )
        assert r1.status_code == 200
        d1 = r1.json()
        assert d1["is_mock"] is False
        assert d1["language_metadata"]["detected_language"] == "hi"
        assert d1["language_metadata"]["is_mixed_language"] is True
        assert d1["language_metadata"]["output_language"] == "hi"
        assert d1["template_analysis"]["selected_template"] == "website"
        assert d1["confirmed_requirements"][0]["original_quote"] == "restaurant website"

        scope_draft = ScopeCompareDraft(
            added_requirements=[
                AddedChangeDraft(
                    title="Online booking",
                    updated_text="Added online table booking.",
                    reason="Present in updated request only.",
                    evidence_quote="online table booking",
                    priority="High",
                    status="Confirmed",
                )
            ]
        )
        fake_scope_client = _FakeGeminiClient(
            result=SimpleNamespace(
                prompt_feedback=None,
                candidates=[SimpleNamespace(finish_reason="STOP")],
                parsed=scope_draft,
                text=None,
            )
        )
        monkeypatch.setattr(
            GeminiAnalysisProvider, "_get_client", lambda self: fake_scope_client
        )
        r2 = _asgi_request(
            "POST",
            "/api/scope/compare",
            json={
                "original_request": "Build a website with contact form.",
                "updated_request": "Build a website with contact form and online table booking.",
                "provider": "gemini",
            },
        )
        assert r2.status_code == 200
        d2 = r2.json()
        assert d2["is_mock"] is False
        assert d2["summary"]["added_count"] == 1
        assert d2["added_requirements"][0]["id"] == "add-1"
    finally:
        app.dependency_overrides.clear()
