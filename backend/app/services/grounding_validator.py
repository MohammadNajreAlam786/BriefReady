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
    LanguageMetadata,
    MissingInformation,
    ProjectBrief,
    TemplateBriefResult,
    TemplateFieldResult,
    UnclearRequirement,
)
from app.services.language_service import (
    LOCALIZED_TBC,
    detect_language,
    get_tbc,
    resolve_output_language,
)
from app.services.providers.base import EvidenceValidationError
from app.services.template_registry import (
    TEMPLATE_DEFINITIONS,
    build_grounded_template_fields,
    suggest_project_template,
)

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
    "जल्दी",
    "आकर्षक",
    "आधुनिक",
    "त्वरित",
    "త్వరగా",
    "ఆకర్షణీయమైన",
    "rápido",
    "atractivo",
    "rapide",
    "attrayant",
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


def _is_tbc_value(cleaned: str) -> bool:
    """Return True when `cleaned` represents an unconfirmed / TBC placeholder."""
    low = cleaned.lower()
    if not low or low == TBC.lower():
        return True
    return any(low == tbc.lower() for tbc in LOCALIZED_TBC.values())


def _unwrap_outer_delimiters(text: str) -> str:
    """Strip outer quote/backtick pairs or leading list bullet markers if present."""
    candidate = text.strip()
    quote_pairs = [('"', '"'), ("'", "'"), ("“", "”"), ("‘", "’"), ("`", "`")]
    changed = True
    while changed and len(candidate) >= 2:
        changed = False
        for left, right in quote_pairs:
            if candidate.startswith(left) and candidate.endswith(right):
                candidate = candidate[len(left) : -len(right)].strip()
                changed = True
                break
    for prefix in ("- ", "* ", "• "):
        if candidate.startswith(prefix) and len(candidate) > len(prefix):
            candidate = candidate[len(prefix) :].strip()
    return candidate


def _extract_exact_contiguous_quote(raw_quote: str, original_request: str) -> str | None:
    """Resolve `raw_quote` to an exact contiguous substring of `original_request`.

    Permits only safe outer quote/bullet unwrapping and whitespace/line-ending
    alignment returning the literal slice from `original_request`. Rejects
    ellipses/stitched statements, paraphrases, translations, and inventions.
    """
    stripped = (raw_quote or "").strip()
    if not stripped:
        return None
    if stripped in original_request:
        return stripped

    unwrapped = _unwrap_outer_delimiters(stripped)
    if not unwrapped:
        return None
    if unwrapped in original_request:
        return unwrapped

    # Never accept stitched multi-clause quotes containing ellipses
    if "..." in unwrapped or "…" in unwrapped:
        return None

    parts = unwrapped.split()
    if not parts:
        return None

    whitespace_aligned_pattern = r"\s+".join(re.escape(part) for part in parts)
    match = re.search(whitespace_aligned_pattern, original_request)
    if match:
        return original_request[match.start() : match.end()]

    return None


def _sanitize_brief_field(
    value: str,
    original_request_lower: str,
    evidence_pattern: re.Pattern[str] | None = None,
    require_confirmed: bool = False,
    has_confirmed: bool = True,
    tbc_label: str = TBC,
) -> str:
    """Return a grounded brief field value or localized 'To be confirmed'."""
    cleaned = (value or "").strip()
    if _is_tbc_value(cleaned):
        return tbc_label

    if require_confirmed and not has_confirmed:
        return tbc_label

    if _contains_ungrounded_tech(cleaned, original_request_lower):
        return tbc_label

    if evidence_pattern is not None and not evidence_pattern.search(original_request_lower):
        return tbc_label

    return cleaned


def validate_and_normalize_draft(
    draft: AnalysisDraft,
    original_request: str,
    provider_name: str,
    is_mock: bool,
    input_language: str = "auto",
    output_language: str = "en",
    project_type: str = "auto",
) -> AnalyzeResponse:
    """Validate provider draft against strict grounding rules, language rules, and templates."""
    request_lower = original_request.lower()
    lang_info = detect_language(original_request, requested_input=input_language)
    output_code, output_name = resolve_output_language(
        output_language, str(lang_info["detected_language"])
    )
    tbc_label = get_tbc(output_code)
    language_meta = LanguageMetadata(
        input_language_requested=str(lang_info["input_language_requested"]),
        detected_language=str(lang_info["detected_language"]),
        detected_language_name=str(lang_info["detected_language_name"]),
        is_mixed_language=bool(lang_info["is_mixed_language"]),
        output_language=output_code,
        output_language_name=output_name,
        detection_method=str(lang_info["detection_method"]),
    )

    # 1. Validate confirmed requirements: exact substring quote required, no vague terms
    confirmed_items: list[ConfirmedRequirement] = []
    confirmed_quotes_lower: set[str] = set()

    for item in draft.confirmed_requirements:
        title = item.title.strip()
        explanation = item.explanation.strip()

        if not title or not explanation:
            raise EvidenceValidationError(
                "Confirmed requirement is missing a valid title or explanation."
            )

        primary_quote = _extract_exact_contiguous_quote(
            item.original_quote, original_request
        )
        if not primary_quote:
            raise EvidenceValidationError(
                f"Confirmed requirement '{title}' failed exact evidence verification against the original request."
            )

        validated_quotes: list[str] = [primary_quote]
        seen_quotes: set[str] = {primary_quote}

        for extra_raw in getattr(item, "evidence_quotes", []) or []:
            if not (extra_raw or "").strip():
                continue
            extra_exact = _extract_exact_contiguous_quote(extra_raw, original_request)
            if not extra_exact:
                raise EvidenceValidationError(
                    f"Confirmed requirement '{title}' failed exact evidence verification on multi-quote entry."
                )
            if extra_exact not in seen_quotes:
                seen_quotes.add(extra_exact)
                validated_quotes.append(extra_exact)

        for vq in validated_quotes:
            if vq.lower() in VAGUE_CONFIRMED_PHRASES:
                raise EvidenceValidationError(
                    f"Ambiguous wording '{vq}' cannot be classified as a confirmed requirement."
                )
        if title.lower() in VAGUE_CONFIRMED_PHRASES:
            raise EvidenceValidationError(
                f"Ambiguous wording '{primary_quote}' cannot be classified as a confirmed requirement."
            )

        for vq in validated_quotes:
            confirmed_quotes_lower.add(vq.lower())

        confirmed_items.append(
            ConfirmedRequirement(
                id=f"conf-{len(confirmed_items) + 1}",
                title=title,
                explanation=explanation,
                original_quote=validated_quotes[0],
                evidence_quotes=validated_quotes,
                evidence_indicator=(
                    f"{len(validated_quotes)} exact phrases matched in request"
                    if len(validated_quotes) > 1
                    else "Exact phrase matched in request"
                ),
            )
        )

    # 2. Validate unclear requirements: exact substring wording required & distinct from confirmed
    unclear_items: list[UnclearRequirement] = []
    for item in draft.unclear_requirements:
        requirement = item.requirement.strip()
        why_needed = item.why_clarification_needed.strip()

        if not requirement or not why_needed:
            raise EvidenceValidationError(
                "Unclear requirement is missing a label or clarification explanation."
            )

        wording = _extract_exact_contiguous_quote(item.original_wording, original_request)
        if not wording:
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
            tbc_label=tbc_label,
        ),
        project_objectives=_sanitize_brief_field(
            raw_brief.project_objectives,
            request_lower,
            evidence_pattern=OBJECTIVE_EVIDENCE_PATTERN,
            tbc_label=tbc_label,
        ),
        scope_of_work=_sanitize_brief_field(
            raw_brief.scope_of_work,
            request_lower,
            require_confirmed=True,
            has_confirmed=has_confirmed,
            tbc_label=tbc_label,
        ),
        deliverables=_sanitize_brief_field(
            raw_brief.deliverables,
            request_lower,
            require_confirmed=True,
            has_confirmed=has_confirmed,
            tbc_label=tbc_label,
        ),
        features=_sanitize_brief_field(
            raw_brief.features,
            request_lower,
            require_confirmed=True,
            has_confirmed=has_confirmed,
            tbc_label=tbc_label,
        ),
        constraints=_sanitize_brief_field(
            raw_brief.constraints,
            request_lower,
            evidence_pattern=CONSTRAINT_EVIDENCE_PATTERN,
            tbc_label=tbc_label,
        ),
        timeline=_sanitize_brief_field(
            raw_brief.timeline,
            request_lower,
            evidence_pattern=TIMELINE_EVIDENCE_PATTERN,
            tbc_label=tbc_label,
        ),
        responsibilities=_sanitize_brief_field(
            raw_brief.responsibilities,
            request_lower,
            evidence_pattern=RESPONSIBILITY_EVIDENCE_PATTERN,
            tbc_label=tbc_label,
        ),
        acceptance_criteria=_sanitize_brief_field(
            raw_brief.acceptance_criteria,
            request_lower,
            evidence_pattern=ACCEPTANCE_EVIDENCE_PATTERN,
            tbc_label=tbc_label,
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

    suggested_tpl, suggestion_reason = suggest_project_template(original_request)
    selected_tpl = (
        suggested_tpl
        if project_type == "auto" or project_type not in TEMPLATE_DEFINITIONS
        else project_type
    )
    tpl_def = TEMPLATE_DEFINITIONS[selected_tpl]

    deadline_match = TIMELINE_EVIDENCE_PATTERN.search(original_request)
    budget_match = CONSTRAINT_EVIDENCE_PATTERN.search(original_request)
    fallback_fields = build_grounded_template_fields(
        category=selected_tpl,
        request_text=original_request,
        confirmed=confirmed_items,
        unclear=unclear_items,
        explicit_deadline=original_request[deadline_match.start() : deadline_match.end()]
        if deadline_match
        else None,
        explicit_budget=original_request[budget_match.start() : budget_match.end()]
        if budget_match
        else None,
        open_questions_count=len(question_items),
        tbc_label=tbc_label,
    )
    fallback_by_key = {f.key: f for f in fallback_fields}
    draft_by_key = {f.key: f for f in draft.template_fields}

    validated_template_fields: list[TemplateFieldResult] = []
    for key, label in tpl_def["fields"]:  # type: ignore[misc]
        draft_field = draft_by_key.get(key)
        if draft_field is None:
            validated_template_fields.append(fallback_by_key[key])
            continue

        fallback_field = fallback_by_key[key]
        if draft_field.value == fallback_field.value and draft_field.status == fallback_field.status:
            validated_template_fields.append(fallback_field)
            continue

        evidence_pat = None
        if key == "timeline":
            evidence_pat = TIMELINE_EVIDENCE_PATTERN
        elif key == "budget":
            evidence_pat = CONSTRAINT_EVIDENCE_PATTERN
        elif key == "project_objective":
            evidence_pat = OBJECTIVE_EVIDENCE_PATTERN

        sanitized_val = _sanitize_brief_field(
            draft_field.value,
            request_lower,
            evidence_pattern=evidence_pat,
            tbc_label=tbc_label,
        )
        if _is_tbc_value(sanitized_val):
            status = "To be confirmed"
        elif draft_field.status in ("Confirmed", "Unclear", "To be confirmed"):
            status = draft_field.status
        else:
            status = "Unclear"
        validated_template_fields.append(
            TemplateFieldResult(
                key=key,
                label=label,
                value=sanitized_val,
                status=status,
            )
        )

    template_analysis = TemplateBriefResult(
        selected_template=selected_tpl,
        suggested_template=suggested_tpl,
        suggestion_reason=suggestion_reason,
        template_label=str(tpl_def["label"]),
        fields=validated_template_fields,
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
        language_metadata=language_meta,
        template_analysis=template_analysis,
    )
