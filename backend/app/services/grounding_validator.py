"""Shared grounding and validation layer for all analysis providers.

Runs after mock or Gemini providers return an AnalysisDraft.
Enforces exact verbatim evidence traceability, separates unclear wording from
confirmed requirements, prevents ungrounded assumptions in the project brief,
and generates all sequential backend IDs.
"""

import re
from app.schemas.analysis_draft import AnalysisDraft
from app.schemas.response import (
    AnalyzeResponse,
    ChecklistItem,
    ClientQuestion,
    ConfirmedRequirement,
    MissingInformation,
    ProjectBrief,
    UnclearRequirement,
)
from app.services.providers.base import EvidenceValidationError

TBC = "To be confirmed"

VAGUE_CONFIRMED_PHRASES = {
    "modern",
    "modern design",
    "attractive",
    "attractive design",
    "quickly",
    "fast",
    "asap",
    "soon",
    "urgent",
    "nice",
    "clean",
    "sleek",
    "professional",
    "simple",
    "user-friendly",
    "easy to use",
    "intuitive",
    "good",
    "best",
    "affordable",
    "cheap",
    "scalable",
    "secure",
    "high performance",
}

UNGROUNDED_TECH_TERMS = (
    "react",
    "next.js",
    "nextjs",
    "vue",
    "angular",
    "svelte",
    "tailwind",
    "bootstrap",
    "fastapi",
    "django",
    "flask",
    "express",
    "node.js",
    "nodejs",
    "postgresql",
    "postgres",
    "mysql",
    "mongodb",
    "sqlite",
    "firebase",
    "supabase",
    "aws",
    "vercel",
    "render",
    "docker",
    "kubernetes",
    "flutter",
    "react native",
)

TIMELINE_EVIDENCE_PATTERN = re.compile(
    r"\b(?:\d+\s+(?:days?|weeks?|months?|years?)|"
    r"(?:by|before)\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s*\d*|"
    r"deadline|q[1-4]\b|20\d{2}\b)",
    flags=re.IGNORECASE,
)

CONSTRAINT_EVIDENCE_PATTERN = re.compile(
    r"(?:\$\s?\d|€\s?\d|£\s?\d|\b(?:usd|eur|budget|cost|price|limit|max|maximum|"
    r"compliance|hipaa|gdpr|wcag|pci)\b)",
    flags=re.IGNORECASE,
)

OBJECTIVE_EVIDENCE_PATTERN = re.compile(
    r"\b(?:goal|objective|aim|purpose|increase|reduce|boost|improve|in order to|so that)\b",
    flags=re.IGNORECASE,
)

RESPONSIBILITY_EVIDENCE_PATTERN = re.compile(
    r"\b(?:client will|we will provide|you will|team will|responsible|ownership|provide content|supply)\b",
    flags=re.IGNORECASE,
)

ACCEPTANCE_EVIDENCE_PATTERN = re.compile(
    r"\b(?:acceptance|sign-?off|criteria|complete when|launch when|verified)\b",
    flags=re.IGNORECASE,
)


def _contains_ungrounded_tech(field_text: str, original_request_lower: str) -> bool:
    """Return True if `field_text` introduces specific tech stack terms absent from the request."""
    field_lower = field_text.lower()
    for term in UNGROUNDED_TECH_TERMS:
        pattern = rf"\b{re.escape(term)}\b"
        if re.search(pattern, field_lower) and not re.search(pattern, original_request_lower):
            return True
    return False


def _sanitize_brief_field(
    value: str,
    original_request_lower: str,
    evidence_pattern: re.Pattern[str] | None = None,
    require_confirmed: bool = False,
    has_confirmed: bool = True,
) -> str:
    """Return a grounded brief field value or 'To be confirmed'."""
    cleaned = (value or "").strip()
    if not cleaned or cleaned.lower() == TBC.lower():
        return TBC

    if require_confirmed and not has_confirmed:
        return TBC

    if _contains_ungrounded_tech(cleaned, original_request_lower):
        return TBC

    if evidence_pattern is not None and not evidence_pattern.search(original_request_lower):
        return TBC

    return cleaned


def validate_and_normalize_draft(
    draft: AnalysisDraft,
    original_request: str,
    provider_name: str,
    is_mock: bool,
) -> AnalyzeResponse:
    """Validate provider draft against strict grounding rules and assign backend IDs."""
    request_lower = original_request.lower()

    # 1. Validate confirmed requirements: exact substring quote required, no vague terms
    confirmed_items: list[ConfirmedRequirement] = []
    confirmed_quotes_lower: set[str] = set()

    for item in draft.confirmed_requirements:
        quote = item.original_quote.strip()
        title = item.title.strip()
        explanation = item.explanation.strip()

        if not title or not explanation:
            raise EvidenceValidationError(
                "Confirmed requirement is missing a valid title or explanation."
            )

        if not quote or quote not in original_request:
            raise EvidenceValidationError(
                f"Confirmed requirement '{title}' failed exact evidence verification against the original request."
            )

        if quote.lower() in VAGUE_CONFIRMED_PHRASES or title.lower() in VAGUE_CONFIRMED_PHRASES:
            raise EvidenceValidationError(
                f"Ambiguous wording '{quote}' cannot be classified as a confirmed requirement."
            )

        confirmed_quotes_lower.add(quote.lower())
        confirmed_items.append(
            ConfirmedRequirement(
                id=f"conf-{len(confirmed_items) + 1}",
                title=title,
                explanation=explanation,
                original_quote=quote,
                evidence_indicator="Exact phrase matched in request",
            )
        )

    # 2. Validate unclear requirements: exact substring wording required & distinct from confirmed
    unclear_items: list[UnclearRequirement] = []
    for item in draft.unclear_requirements:
        wording = item.original_wording.strip()
        requirement = item.requirement.strip()
        why_needed = item.why_clarification_needed.strip()

        if not requirement or not why_needed:
            raise EvidenceValidationError(
                "Unclear requirement is missing a label or clarification explanation."
            )

        if not wording or wording not in original_request:
            raise EvidenceValidationError(
                f"Unclear requirement '{requirement}' failed exact wording verification against the original request."
            )

        if wording.lower() in confirmed_quotes_lower:
            raise EvidenceValidationError(
                f"Wording '{wording}' cannot appear as both confirmed and unclear."
            )

        unclear_items.append(
            UnclearRequirement(
                id=f"unc-{len(unclear_items) + 1}",
                requirement=requirement,
                original_wording=wording,
                why_clarification_needed=why_needed,
            )
        )

    # 3. Validate and deduplicate missing information
    missing_items: list[MissingInformation] = []
    seen_missing_keys: set[str] = set()
    for item in draft.missing_information:
        decision = item.missing_decision.strip()
        why_matters = item.why_it_matters.strip()
        suggested = item.suggested_clarification.strip()

        if not decision or not why_matters or not suggested:
            raise EvidenceValidationError(
                "Missing information item contains empty required fields."
            )

        normalized = " ".join(decision.lower().split())
        semantic_key = (
            "design-references-ux"
            if "design reference" in normalized or "ux expectation" in normalized
            else normalized
        )
        if semantic_key in seen_missing_keys:
            continue
        seen_missing_keys.add(semantic_key)

        missing_items.append(
            MissingInformation(
                id=f"miss-{len(missing_items) + 1}",
                missing_decision=decision,
                why_it_matters=why_matters,
                suggested_clarification=suggested,
            )
        )

    if not missing_items:
        raise EvidenceValidationError(
            "Analysis must include at least one validated missing-information item."
        )

    # 4. Validate and ground project brief fields
    has_confirmed = len(confirmed_items) > 0
    raw_brief = draft.project_brief
    validated_brief = ProjectBrief(
        project_overview=_sanitize_brief_field(
            raw_brief.project_overview,
            request_lower,
            require_confirmed=True,
            has_confirmed=has_confirmed,
        ),
        project_objectives=_sanitize_brief_field(
            raw_brief.project_objectives,
            request_lower,
            evidence_pattern=OBJECTIVE_EVIDENCE_PATTERN,
        ),
        scope_of_work=_sanitize_brief_field(
            raw_brief.scope_of_work,
            request_lower,
            require_confirmed=True,
            has_confirmed=has_confirmed,
        ),
        deliverables=_sanitize_brief_field(
            raw_brief.deliverables,
            request_lower,
            require_confirmed=True,
            has_confirmed=has_confirmed,
        ),
        features=_sanitize_brief_field(
            raw_brief.features,
            request_lower,
            require_confirmed=True,
            has_confirmed=has_confirmed,
        ),
        constraints=_sanitize_brief_field(
            raw_brief.constraints,
            request_lower,
            evidence_pattern=CONSTRAINT_EVIDENCE_PATTERN,
        ),
        timeline=_sanitize_brief_field(
            raw_brief.timeline,
            request_lower,
            evidence_pattern=TIMELINE_EVIDENCE_PATTERN,
        ),
        responsibilities=_sanitize_brief_field(
            raw_brief.responsibilities,
            request_lower,
            evidence_pattern=RESPONSIBILITY_EVIDENCE_PATTERN,
        ),
        acceptance_criteria=_sanitize_brief_field(
            raw_brief.acceptance_criteria,
            request_lower,
            evidence_pattern=ACCEPTANCE_EVIDENCE_PATTERN,
        ),
    )

    # 5. Validate deliverables checklist and assign backend IDs
    checklist_items: list[ChecklistItem] = []
    for item in draft.deliverables_checklist:
        text = item.text.strip()
        if text:
            checklist_items.append(
                ChecklistItem(
                    id=f"chk-{len(checklist_items) + 1}",
                    text=text,
                    completed=False,
                )
            )

    if not checklist_items:
        raise EvidenceValidationError(
            "Analysis must include at least one deliverables checklist item."
        )

    # 6. Validate client clarification questions and assign backend IDs
    question_items: list[ClientQuestion] = []
    for item in draft.client_questions:
        q_text = item.question.strip()
        if not q_text:
            raise EvidenceValidationError(
                "Client clarification question cannot be empty."
            )
        question_items.append(
            ClientQuestion(
                id=f"q-{len(question_items) + 1}",
                question=q_text,
                priority=item.priority,
            )
        )

    if not question_items:
        raise EvidenceValidationError(
            "Analysis must include at least one client clarification question."
        )

    if is_mock:
        analysis_mode = "mock_stage_1"
        disclaimer = (
            "Mock / Demo Analysis: Generated by the deterministic mock service "
            "(no external AI call). Switch to Google Gemini for live AI analysis."
        )
    else:
        analysis_mode = provider_name
        disclaimer = (
            "Live AI Analysis (Google Gemini): Every confirmed requirement and brief field "
            "passed backend evidence grounding verification. Unconfirmed items remain marked 'To be confirmed'."
        )

    return AnalyzeResponse(
        original_request=original_request,
        analysis_mode=analysis_mode,
        is_mock=is_mock,
        disclaimer=disclaimer,
        confirmed_requirements=confirmed_items,
        unclear_requirements=unclear_items,
        missing_information=missing_items,
        project_brief=validated_brief,
        deliverables_checklist=checklist_items,
        client_questions=question_items,
    )
