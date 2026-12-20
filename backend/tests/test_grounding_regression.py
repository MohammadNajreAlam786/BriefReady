"""Regression tests for Gemini evidence-grounding fix and bounded corrective retry.

Covers:
- Reproduction of the 4,341-character e-commerce 'Multi-platform support' failure
- Valid exact evidence and multi-quote support on Confirmed requirements
- Rejection of paraphrased and missing evidence without validator bypass
- Bounded 1-time corrective retry (succeeds on valid retry; returns 502 on repeated failure)
- Hindi, Telugu, and mixed-language verbatim quote preservation
- Continued Mock Analysis compatibility on the same 4,341-character request
"""

import asyncio
import json
import logging
from types import SimpleNamespace
import httpx
import pytest
from app.api.routes import get_analysis_service
from app.core.config import Settings, get_settings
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
from app.services.providers.base import EvidenceValidationError
from app.services.providers.gemini_provider import GeminiAnalysisProvider
from app.services.rate_limiter import GeminiTrafficGuard


def _build_4341_char_ecommerce_request() -> str:
    """Build a realistic ~4,341-char e-commerce request mentioning multiple platforms in separate sections."""
    base = (
        "We are planning to launch an enterprise-ready e-commerce platform for our retail brand.\n\n"
        "Platform & Accessibility Scope:\n"
        "1. Customers must be able to browse and purchase products through a responsive web storefront on desktop browsers.\n"
        "2. Returning shoppers also need dedicated native iOS and Android mobile apps for quick repeat ordering.\n\n"
        "Core Storefront & Operations Features:\n"
        "- Product catalog with category filtering, size variants, and high-resolution galleries.\n"
        "- Shopping cart and checkout with promo codes and guest checkout support.\n"
        "- Payment integration supporting credit cards, UPI, and wallet refunds.\n"
        "- Order management tracking fulfillment statuses from placement through delivery.\n"
        "- Admin dashboard for merchandising teams to update stock levels and pricing.\n"
        "- User login and customer profile pages with saved addresses.\n\n"
        "Additional business context for the proposal review: "
    )
    filler_sentence = (
        "Our operations team needs clear reporting across regional warehouses, transparent shipping status updates, "
        "automated tax breakdowns per invoice, clean role separation for catalog editors, and predictable handoff documentation. "
    )
    text = base
    while len(text) + len(filler_sentence) <= 4341:
        text += filler_sentence
    if len(text) < 4341:
        text += "x" * (4341 - len(text))
    assert len(text) == 4341
    return text


ECOMMERCE_4341_REQUEST = _build_4341_char_ecommerce_request()


def _make_base_draft(confirmed_items: list[ConfirmedRequirementDraft]) -> AnalysisDraft:
    return AnalysisDraft(
        confirmed_requirements=confirmed_items,
        unclear_requirements=[
            UnclearRequirementDraft(
                requirement="Clean role separation scope",
                original_wording="clean role separation",
                why_clarification_needed="Exact permission matrix for catalog editors must be specified.",
            )
        ],
        missing_information=[
            MissingInformationDraft(
                missing_decision="Exact deadline",
                why_it_matters="Target launch timeline is needed for milestone planning.",
                suggested_clarification="What is your target launch date?",
            )
        ],
        project_brief=ProjectBrief(
            project_overview="To be confirmed",
            project_objectives="To be confirmed",
            scope_of_work="E-commerce storefront and operations platform",
            deliverables="Web storefront and mobile apps",
            features="Product catalog, cart and checkout, payment integration, admin dashboard",
            constraints="To be confirmed",
            timeline="To be confirmed",
            responsibilities="To be confirmed",
            acceptance_criteria="To be confirmed",
        ),
        deliverables_checklist=[ChecklistItemDraft(text="Confirm exact launch deadline")],
        client_questions=[
            ClientQuestionDraft(question="What is your target launch date?", priority="High")
        ],
    )


class _SequentialFakeModels:
    def __init__(self, responses: list[object]) -> None:
        self._responses = list(responses)
        self.calls: list[dict] = []

    async def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        idx = min(len(self.calls) - 1, len(self._responses) - 1)
        return self._responses[idx]


class _SequentialFakeClient:
    def __init__(self, responses: list[object]) -> None:
        self.aio = SimpleNamespace(models=_SequentialFakeModels(responses))


def _parsed_resp(draft: AnalysisDraft):
    return SimpleNamespace(
        prompt_feedback=None,
        candidates=[SimpleNamespace(finish_reason="STOP")],
        parsed=draft,
        text=None,
    )


def _asgi_post_analyze(payload: dict) -> httpx.Response:
    async def _call() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://testserver"
        ) as client:
            return await client.post("/api/analyze", json=payload)

    return asyncio.run(_call())


# ---------------------------------------------------------------------------
# 1. Reproduction & Exact/Multi-Quote Grounding Tests
# ---------------------------------------------------------------------------


def test_mock_succeeds_on_4341_char_ecommerce_request():
    app.dependency_overrides[get_settings] = lambda: Settings(gemini_api_key="")
    try:
        resp = _asgi_post_analyze(
            {"request_text": ECOMMERCE_4341_REQUEST, "provider": "mock"}
        )
    finally:
        app.dependency_overrides.clear()

    assert resp.status_code == 200
    data = resp.json()
    assert data["is_mock"] is True
    assert data["template_analysis"]["selected_template"] == "ecommerce"
    assert len(data["confirmed_requirements"]) >= 4
    for item in data["confirmed_requirements"]:
        assert item["original_quote"] in ECOMMERCE_4341_REQUEST


def test_gemini_multi_platform_support_with_valid_exact_evidence_passes():
    draft = _make_base_draft(
        [
            ConfirmedRequirementDraft(
                title="Multi-platform support",
                explanation="Supports both web and native mobile apps.",
                original_quote="responsive web storefront on desktop browsers",
                evidence_quotes=[
                    "responsive web storefront on desktop browsers",
                    "native iOS and Android mobile apps",
                ],
            )
        ]
    )

    result = validate_and_normalize_draft(
        draft=draft,
        original_request=ECOMMERCE_4341_REQUEST,
        provider_name="gemini",
        is_mock=False,
        project_type="ecommerce",
    )
    confirmed = result.confirmed_requirements[0]
    assert confirmed.title == "Multi-platform support"
    assert confirmed.original_quote == "responsive web storefront on desktop browsers"
    assert confirmed.evidence_quotes == [
        "responsive web storefront on desktop browsers",
        "native iOS and Android mobile apps",
    ]
    assert all(q in ECOMMERCE_4341_REQUEST for q in confirmed.evidence_quotes)


def test_paraphrased_and_missing_evidence_are_strictly_rejected():
    # Paraphrased / stitched quote reproduces exact production failure message
    paraphrased_draft = _make_base_draft(
        [
            ConfirmedRequirementDraft(
                title="Multi-platform support",
                explanation="Synthesized across desktop web and mobile.",
                original_quote="web storefront ... iOS and Android apps",
            )
        ]
    )
    with pytest.raises(
        EvidenceValidationError,
        match="Confirmed requirement 'Multi-platform support' failed exact evidence verification",
    ):
        validate_and_normalize_draft(
            draft=paraphrased_draft,
            original_request=ECOMMERCE_4341_REQUEST,
            provider_name="gemini",
            is_mock=False,
        )

    # Purely invented quote is also rejected
    missing_quote_draft = _make_base_draft(
        [
            ConfirmedRequirementDraft(
                title="GraphQL Federation",
                explanation="API layer",
                original_quote="graphql federation gateway",
            )
        ]
    )
    with pytest.raises(EvidenceValidationError):
        validate_and_normalize_draft(
            draft=missing_quote_draft,
            original_request=ECOMMERCE_4341_REQUEST,
            provider_name="gemini",
            is_mock=False,
        )

    # Invalid second entry in evidence_quotes is also rejected (no silent bypass)
    bad_second_quote = _make_base_draft(
        [
            ConfirmedRequirementDraft(
                title="Multi-platform support",
                explanation="Desktop and mobile apps",
                original_quote="responsive web storefront on desktop browsers",
                evidence_quotes=[
                    "responsive web storefront on desktop browsers",
                    "invented cross-platform mobile wrapper",
                ],
            )
        ]
    )
    with pytest.raises(EvidenceValidationError, match="multi-quote entry"):
        validate_and_normalize_draft(
            draft=bad_second_quote,
            original_request=ECOMMERCE_4341_REQUEST,
            provider_name="gemini",
            is_mock=False,
        )


def test_outer_quote_and_line_ending_normalization_recovers_exact_slice():
    crlf_request = "Build an e-commerce store with:\r\n- Payment integration\r\n- Admin dashboard"
    draft = _make_base_draft(
        [
            ConfirmedRequirementDraft(
                title="Payment integration",
                explanation="Client explicitly requested payment integration.",
                original_quote='"Payment integration"',
            )
        ]
    )
    # Remove unclear wording that isn't in crlf_request
    draft.unclear_requirements = []

    res = validate_and_normalize_draft(
        draft=draft,
        original_request=crlf_request,
        provider_name="gemini",
        is_mock=False,
    )
    assert res.confirmed_requirements[0].original_quote == "Payment integration"
    assert res.confirmed_requirements[0].original_quote in crlf_request


# ---------------------------------------------------------------------------
# 2. Bounded Retry & Error Handling Tests
# ---------------------------------------------------------------------------


def test_gemini_bounded_retry_succeeds_after_invalid_first_evidence(caplog):
    caplog.set_level(logging.INFO, logger="briefready")

    invalid_first_draft = _make_base_draft(
        [
            ConfirmedRequirementDraft(
                title="Multi-platform support",
                explanation="Combined desktop and mobile access.",
                original_quote="desktop web storefront and mobile applications across iOS/Android",
            )
        ]
    )
    valid_retry_draft = _make_base_draft(
        [
            ConfirmedRequirementDraft(
                title="Multi-platform support",
                explanation="Explicitly requested for both desktop web and native mobile.",
                original_quote="responsive web storefront on desktop browsers",
                evidence_quotes=[
                    "responsive web storefront on desktop browsers",
                    "native iOS and Android mobile apps",
                ],
            )
        ]
    )

    fake_client = _SequentialFakeClient(
        [_parsed_resp(invalid_first_draft), _parsed_resp(valid_retry_draft)]
    )
    settings = Settings(
        gemini_api_key="AIza-secret-gemini-key",
        gemini_model="gemini-3.1-flash-lite",
    )
    provider = GeminiAnalysisProvider(settings=settings, client=fake_client)
    service = AnalysisService(
        settings=settings,
        provider=provider,
        traffic_guard=GeminiTrafficGuard(max_concurrent=2, max_requests=10),
    )

    try:
        app.dependency_overrides[get_analysis_service] = lambda: service
        resp = _asgi_post_analyze(
            {
                "request_text": ECOMMERCE_4341_REQUEST,
                "provider": "gemini",
                "project_type": "ecommerce",
            }
        )
    finally:
        app.dependency_overrides.clear()

    assert resp.status_code == 200
    data = resp.json()
    assert data["is_mock"] is False
    assert data["confirmed_requirements"][0]["title"] == "Multi-platform support"
    assert len(data["confirmed_requirements"][0]["evidence_quotes"]) == 2
    assert len(fake_client.aio.models.calls) == 2

    # Second call must include corrective instruction telling Gemini to copy verbatim
    second_prompt = fake_client.aio.models.calls[1]["contents"]
    assert "<corrective_instruction>" in second_prompt
    assert "Multi-platform support" in second_prompt

    events = [json.loads(r.message) for r in caplog.records if r.name.startswith("briefready")]
    event_names = [e.get("event") for e in events]
    assert "analysis_grounding_retry_started" in event_names
    assert "analysis_grounding_retry_succeeded" in event_names
    assert "AIza-secret-gemini-key" not in json.dumps(events)


def test_gemini_bounded_retry_exhausted_returns_structured_502_without_fallback(caplog):
    caplog.set_level(logging.INFO, logger="briefready")

    still_bad_draft = _make_base_draft(
        [
            ConfirmedRequirementDraft(
                title="Multi-platform support",
                explanation="Combined desktop and mobile access.",
                original_quote="paraphrased multi platform access not in request",
            )
        ]
    )

    fake_client = _SequentialFakeClient(
        [_parsed_resp(still_bad_draft), _parsed_resp(still_bad_draft)]
    )
    settings = Settings(
        gemini_api_key="AIza-secret-gemini-key",
        gemini_model="gemini-3.1-flash-lite",
    )
    provider = GeminiAnalysisProvider(settings=settings, client=fake_client)
    service = AnalysisService(
        settings=settings,
        provider=provider,
        traffic_guard=GeminiTrafficGuard(max_concurrent=2, max_requests=10),
    )

    try:
        app.dependency_overrides[get_analysis_service] = lambda: service
        resp = _asgi_post_analyze(
            {"request_text": ECOMMERCE_4341_REQUEST, "provider": "gemini"}
        )
    finally:
        app.dependency_overrides.clear()

    assert resp.status_code == 502
    body = resp.json()
    assert body["detail"] == "Analysis output failed evidence grounding verification."
    assert "confirmed_requirements" not in body
    assert "AIza-secret-gemini-key" not in json.dumps(body)
    # Bounded to exactly 2 attempts (initial + 1 retry)
    assert len(fake_client.aio.models.calls) == 2

    events = [json.loads(r.message) for r in caplog.records if r.name.startswith("briefready")]
    assert any(
        e.get("event") == "analysis_grounding_failed" and e.get("retry_attempted") is True
        for e in events
    )


# ---------------------------------------------------------------------------
# 3. Multilingual Verbatim Evidence Preservation (Hindi, Telugu, Mixed)
# ---------------------------------------------------------------------------


def test_gemini_preserves_hindi_telugu_and_mixed_language_verbatim_evidence():
    cases = [
        (
            "मुझे एक आधुनिक वेबसाइट और संपर्क फ़ॉर्म जल्दी चाहिए।",
            "auto",
            "original",
            "hi",
            [
                ConfirmedRequirementDraft(
                    title="वेबसाइट विकास",
                    explanation="वेबसाइट की आवश्यकता है।",
                    original_quote="वेबसाइट",
                ),
                ConfirmedRequirementDraft(
                    title="संपर्क फ़ॉर्म",
                    explanation="संपर्क फ़ॉर्म मांगा गया है।",
                    original_quote="संपर्क फ़ॉर्म",
                ),
            ],
            "जल्दी",
        ),
        (
            "నాకు ఆధునిక వెబ్‌సైట్ మరియు కాంటాక్ట్ ఫారమ్ త్వరగా కావాలి.",
            "auto",
            "original",
            "te",
            [
                ConfirmedRequirementDraft(
                    title="వెబ్‌సైట్",
                    explanation="వెబ్‌సైట్ అవసరం.",
                    original_quote="వెబ్‌సైట్",
                ),
                ConfirmedRequirementDraft(
                    title="కాంటాక్ట్ ఫారమ్",
                    explanation="కాంటాక్ట్ ఫారమ్ అవసరం.",
                    original_quote="కాంటాక్ట్ ఫారమ్",
                ),
            ],
            "త్వరగా",
        ),
        (
            "मुझे restaurant website with online booking और contact form जल्दी चाहिए।",
            "auto",
            "en",
            "hi",
            [
                ConfirmedRequirementDraft(
                    title="Online booking & website",
                    explanation="Requested a restaurant website with online booking and contact form.",
                    original_quote="restaurant website",
                    evidence_quotes=["restaurant website", "online booking", "contact form"],
                )
            ],
            "जल्दी",
        ),
    ]

    for req_text, in_lang, out_lang, expected_lang, confirmed_items, unclear_word in cases:
        draft = AnalysisDraft(
            confirmed_requirements=confirmed_items,
            unclear_requirements=[
                UnclearRequirementDraft(
                    requirement="Timeline expectation",
                    original_wording=unclear_word,
                    why_clarification_needed="Exact launch date needed.",
                )
            ],
            missing_information=[
                MissingInformationDraft(
                    missing_decision="Exact deadline",
                    why_it_matters="Schedule needed.",
                    suggested_clarification="What is your target date?",
                )
            ],
            project_brief=ProjectBrief(
                project_overview="To be confirmed",
                project_objectives="To be confirmed",
                scope_of_work="To be confirmed",
                deliverables="To be confirmed",
                features="To be confirmed",
                constraints="To be confirmed",
                timeline="To be confirmed",
                responsibilities="To be confirmed",
                acceptance_criteria="To be confirmed",
            ),
            deliverables_checklist=[ChecklistItemDraft(text="Confirm exact launch date")],
            client_questions=[
                ClientQuestionDraft(question="What is your target launch date?", priority="High")
            ],
        )

        fake_client = _SequentialFakeClient([_parsed_resp(draft)])
        settings = Settings(
            gemini_api_key="fake-gemini-key", gemini_model="gemini-3.1-flash-lite"
        )
        provider = GeminiAnalysisProvider(settings=settings, client=fake_client)
        service = AnalysisService(
            settings=settings, provider=provider, traffic_guard=GeminiTrafficGuard()
        )
        try:
            app.dependency_overrides[get_analysis_service] = lambda: service
            resp = _asgi_post_analyze(
                {
                    "request_text": req_text,
                    "provider": "gemini",
                    "input_language": in_lang,
                    "output_language": out_lang,
                }
            )
        finally:
            app.dependency_overrides.clear()

        assert resp.status_code == 200
        data = resp.json()
        assert data["language_metadata"]["detected_language"] == expected_lang
        for item in data["confirmed_requirements"]:
            assert item["original_quote"] in req_text
            for eq in item["evidence_quotes"]:
                assert eq in req_text
        for unc in data["unclear_requirements"]:
            assert unc["original_wording"] in req_text
