"""Smart Scope-Change Detection engine and shared scope grounding validator."""

import re
from typing import Literal
from app.schemas.analysis_draft import (
    AddedChangeDraft,
    ModifiedChangeDraft,
    RemovedChangeDraft,
    ScopeCompareDraft,
    UncertainChangeDraft,
)
from app.schemas.response import (
    AddedRequirementChange,
    LanguageMetadata,
    ModifiedRequirementChange,
    RemovedRequirementChange,
    ScopeCompareResponse,
    ScopeSummary,
    UncertainScopeChange,
)
from app.services.language_service import detect_language, resolve_output_language
from app.services.mock_analysis import CONFIRMED_RULES, _find_exact_quote
from app.services.providers.base import EvidenceValidationError

CLAUSE_STOP = r"[^,.;\n]*"

DETAIL_EXPANSION_RULES: list[tuple[str, str]] = [
    ("Contact form", r"\b(?:contact|inquiry)\s*forms?(?:\s+(?:with|including|having)\s+[^,.;\n]+)?"),
    ("Online table booking", r"\b(?:online\s+table\s+booking|table\s+booking|online\s+booking|class\s+booking|reservations?)(?:\s+(?:with|including|for)\s+[^,.;\n]+)?"),
    ("Payment integration", r"\b(?:payments?\s*integration|payment\s*gateways?|checkout|stripe|paypal)(?:\s+(?:with|via|including)\s+[^,.;\n]+)?"),
    ("User authentication", r"\b(?:user\s+login|login|authentication|sign\s*up)(?:\s+(?:with|via|including)\s+[^,.;\n]+)?"),
    ("Admin dashboard", r"\b(?:admin\s*dashboards?|admin\s*panels?|dashboards?)(?:\s+(?:with|for|including)\s+[^,.;\n]+)?"),
    ("Menu page", r"\bmenu\s*pages?(?:\s+(?:with|including)\s+[^,.;\n]+)?"),
]

TIMELINE_PATTERNS = [
    r"\bin\s+\d+\s+(?:days?|weeks?|months?)\b",
    r"\b(?:by|before)\s+(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+\d{1,2}\b",
    r"\bdeadline\s*(?:is|:)\s*[^,.;]+",
]

BUDGET_PATTERNS = [
    r"[$₹€£]\s?\d[\d,]*(?:\.\d{2})?",
    r"\bbudget\s*(?:of|is|:)\s*[^,.;]+",
]

PLATFORM_PATTERNS = [
    r"\bios\s+and\s+android\b|\bandroid\s+and\s+ios\b|\bboth\s+ios\s+and\s+android\b",
    r"\bios\b",
    r"\bandroid\b",
]

VAGUE_UPDATE_PATTERNS = [
    (r"\b(?:modern|attractive|better|improved|sleek|clean|faster|quickly|asap|soon)\b", "Ambiguous modifier or urgency wording changed without concrete specifications."),
]


def _extract_clause(text: str, pattern: str) -> str | None:
    m = re.search(pattern, text, flags=re.IGNORECASE)
    if m:
        return text[m.start() : m.end()].strip()
    return None


def _normalize_phrase(text: str) -> str:
    return " ".join(text.lower().split())


def _is_pure_synonym_or_paraphrase(orig_quote: str, upd_quote: str, title: str) -> bool:
    """Return True if two quotes represent the same unexpanded core concept."""
    o_norm = _normalize_phrase(orig_quote)
    u_norm = _normalize_phrase(upd_quote)
    if o_norm == u_norm:
        return True

    # Strip plural/singular trailing s or simple synonyms for core requirement
    o_stem = re.sub(r"s\b", "", o_norm)
    u_stem = re.sub(r"s\b", "", u_norm)
    if o_stem == u_stem:
        return True

    synonym_groups = [
        {"website", "web site", "site"},
        {"mobile app", "mobile application"},
        {"contact form", "inquiry form"},
        {"login", "user login", "authentication", "sign up"},
        {"e-commerce", "ecommerce", "online store"},
        {"admin panel", "admin dashboard", "dashboard"},
        {"mobile compatibility", "mobile-friendly", "responsive", "responsive design"},
    ]
    for group in synonym_groups:
        if o_norm in group and u_norm in group:
            return True

    return False


def generate_mock_scope_comparison(
    original_request: str,
    updated_request: str,
    original_brief: dict[str, str] | None = None,
) -> ScopeCompareDraft:
    """Deterministically detect added, modified, removed, and uncertain scope changes."""
    if original_request.strip() == updated_request.strip():
        return ScopeCompareDraft()

    orig_features: dict[str, str] = {}
    upd_features: dict[str, str] = {}

    for title, patterns, _ in CONFIRMED_RULES:
        oq = _find_exact_quote(original_request, patterns)
        if oq:
            orig_features[title] = oq
        uq = _find_exact_quote(updated_request, patterns)
        if uq:
            upd_features[title] = uq

    # Expand detail clauses where applicable
    orig_clauses: dict[str, str] = dict(orig_features)
    upd_clauses: dict[str, str] = dict(upd_features)
    for title, clause_pattern in DETAIL_EXPANSION_RULES:
        if title in orig_features:
            oc = _extract_clause(original_request, clause_pattern)
            if oc:
                orig_clauses[title] = oc
        if title in upd_features:
            uc = _extract_clause(updated_request, clause_pattern)
            if uc:
                upd_clauses[title] = uc

    added: list[AddedChangeDraft] = []
    modified: list[ModifiedChangeDraft] = []
    removed: list[RemovedChangeDraft] = []
    uncertain: list[UncertainChangeDraft] = []

    # 1. Added requirements
    for title, upd_quote in upd_features.items():
        if title not in orig_features:
            priority: Literal["High", "Medium", "Low"] = (
                "High"
                if title in {"Payment integration", "Online table booking", "User authentication", "E-commerce storefront", "AI/ML capability"}
                else "Medium"
            )
            added.append(
                AddedChangeDraft(
                    title=title,
                    updated_text=upd_clauses.get(title, upd_quote),
                    reason=f"'{title}' appears in the updated request but was absent from the original request.",
                    evidence_quote=upd_clauses.get(title, upd_quote),
                    priority=priority,
                    status="Confirmed",
                )
            )

    # 2. Removed requirements
    for title, orig_quote in orig_features.items():
        if title not in upd_features:
            priority = (
                "High"
                if title in {"Payment integration", "Online table booking", "User authentication", "E-commerce storefront"}
                else "Medium"
            )
            removed.append(
                RemovedChangeDraft(
                    title=title,
                    original_text=orig_clauses.get(title, orig_quote),
                    reason=f"'{title}' was present in the original request but does not appear in the updated request.",
                    evidence_quote=orig_clauses.get(title, orig_quote),
                    priority=priority,
                    status="Confirmed",
                )
            )

    # 3. Modified requirements (only when concrete scope/details genuinely changed)
    for title in orig_features:
        if title in upd_features:
            o_text = orig_clauses[title]
            u_text = upd_clauses[title]
            if not _is_pure_synonym_or_paraphrase(o_text, u_text, title):
                modified.append(
                    ModifiedChangeDraft(
                        title=title,
                        original_text=o_text,
                        updated_text=u_text,
                        reason=f"Scope details for '{title}' expanded or changed from '{o_text}' to '{u_text}'.",
                        original_evidence_quote=o_text,
                        updated_evidence_quote=u_text,
                        priority="High" if len(u_text) > len(o_text) + 6 else "Medium",
                        status="Confirmed",
                    )
                )

    # 4. Timeline / budget / platform modifications
    orig_tl = _find_exact_quote(original_request, TIMELINE_PATTERNS)
    upd_tl = _find_exact_quote(updated_request, TIMELINE_PATTERNS)
    if orig_tl and upd_tl and _normalize_phrase(orig_tl) != _normalize_phrase(upd_tl):
        modified.append(
            ModifiedChangeDraft(
                title="Project timeline",
                original_text=orig_tl,
                updated_text=upd_tl,
                reason=f"Explicit timeline changed from '{orig_tl}' to '{upd_tl}'.",
                original_evidence_quote=orig_tl,
                updated_evidence_quote=upd_tl,
                priority="High",
                status="Confirmed",
            )
        )
    elif upd_tl and not orig_tl:
        added.append(
            AddedChangeDraft(
                title="Explicit deadline / timeline",
                updated_text=upd_tl,
                reason="A concrete timeline constraint was introduced in the updated request.",
                evidence_quote=upd_tl,
                priority="High",
                status="Confirmed",
            )
        )
    elif orig_tl and not upd_tl:
        removed.append(
            RemovedChangeDraft(
                title="Explicit deadline / timeline",
                original_text=orig_tl,
                reason="The previously stated timeline constraint was omitted from the updated request.",
                evidence_quote=orig_tl,
                priority="Medium",
                status="Confirmed",
            )
        )

    orig_bg = _find_exact_quote(original_request, BUDGET_PATTERNS)
    upd_bg = _find_exact_quote(updated_request, BUDGET_PATTERNS)
    if orig_bg and upd_bg and _normalize_phrase(orig_bg) != _normalize_phrase(upd_bg):
        modified.append(
            ModifiedChangeDraft(
                title="Project budget",
                original_text=orig_bg,
                updated_text=upd_bg,
                reason=f"Stated budget changed from '{orig_bg}' to '{upd_bg}'.",
                original_evidence_quote=orig_bg,
                updated_evidence_quote=upd_bg,
                priority="High",
                status="Confirmed",
            )
        )
    elif upd_bg and not orig_bg:
        added.append(
            AddedChangeDraft(
                title="Project budget",
                updated_text=upd_bg,
                reason="A budget constraint was added in the updated request.",
                evidence_quote=upd_bg,
                priority="High",
                status="Confirmed",
            )
        )

    orig_plat = _find_exact_quote(original_request, PLATFORM_PATTERNS)
    upd_plat = _find_exact_quote(updated_request, PLATFORM_PATTERNS)
    if orig_plat and upd_plat and _normalize_phrase(orig_plat) != _normalize_phrase(upd_plat):
        modified.append(
            ModifiedChangeDraft(
                title="Target mobile platform",
                original_text=orig_plat,
                updated_text=upd_plat,
                reason=f"Target platform scope changed from '{orig_plat}' to '{upd_plat}'.",
                original_evidence_quote=orig_plat,
                updated_evidence_quote=upd_plat,
                priority="High",
                status="Confirmed",
            )
        )

    # 5. Uncertain / ambiguous wording changes
    for pattern, why in VAGUE_UPDATE_PATTERNS:
        uq = _find_exact_quote(updated_request, [pattern])
        oq = _find_exact_quote(original_request, [pattern])
        if uq and not oq:
            uncertain.append(
                UncertainChangeDraft(
                    description=f"Ambiguous qualifier introduced: '{uq}'",
                    original_evidence_quote="",
                    updated_evidence_quote=uq,
                    reason=why,
                    priority="Low",
                )
            )

    # If text changed meaningfully but no structured rule matched, flag as uncertain rather than inventing changes
    if not (added or modified or removed or uncertain):
        orig_words = set(re.findall(r"\w+", original_request.lower()))
        upd_words = set(re.findall(r"\w+", updated_request.lower()))
        if orig_words != upd_words:
            uncertain.append(
                UncertainChangeDraft(
                    description="Wording changed without clear functional scope delta",
                    original_evidence_quote=original_request[:120],
                    updated_evidence_quote=updated_request[:120],
                    reason=(
                        "The updated text differs in wording, but there is insufficient deterministic "
                        "evidence of a concrete functional addition, modification, or removal."
                    ),
                    priority="Low",
                )
            )

    return ScopeCompareDraft(
        added_requirements=added,
        modified_requirements=modified,
        removed_requirements=removed,
        uncertain_changes=uncertain,
    )


def _compute_overall_impact(
    added: list[AddedRequirementChange],
    modified: list[ModifiedRequirementChange],
    removed: list[RemovedRequirementChange],
    uncertain: list[UncertainScopeChange],
) -> Literal["None", "Low", "Medium", "High"]:
    total_confirmed = len(added) + len(modified) + len(removed)
    if total_confirmed == 0 and len(uncertain) == 0:
        return "None"
    high_count = sum(
        1 for item in [*added, *modified, *removed] if item.priority == "High"
    )
    if total_confirmed >= 3 or high_count >= 2:
        return "High"
    if total_confirmed >= 1:
        return "Medium" if high_count >= 1 or total_confirmed >= 2 else "Low"
    return "Low"


def validate_and_normalize_scope_draft(
    draft: ScopeCompareDraft,
    original_request: str,
    updated_request: str,
    provider_name: str,
    is_mock: bool,
    input_language: str = "auto",
    output_language: str = "en",
) -> ScopeCompareResponse:
    """Validate every scope change against exact source substrings and assign backend IDs."""
    lang_info = detect_language(updated_request, requested_input=input_language)
    out_code, out_name = resolve_output_language(output_language, str(lang_info["detected_language"]))
    language_meta = LanguageMetadata(
        input_language_requested=str(lang_info["input_language_requested"]),
        detected_language=str(lang_info["detected_language"]),
        detected_language_name=str(lang_info["detected_language_name"]),
        is_mixed_language=bool(lang_info["is_mixed_language"]),
        output_language=out_code,
        output_language_name=out_name,
        detection_method=str(lang_info["detection_method"]),
    )

    if original_request.strip() == updated_request.strip():
        return ScopeCompareResponse(
            original_request=original_request,
            updated_request=updated_request,
            analysis_mode="mock" if is_mock else provider_name,
            is_mock=is_mock,
            no_changes_detected=True,
            message="Original and updated requests are identical. No scope changes detected.",
            language_metadata=language_meta,
            summary=ScopeSummary(
                added_count=0,
                modified_count=0,
                removed_count=0,
                uncertain_count=0,
                overall_impact="None",
            ),
            added_requirements=[],
            modified_requirements=[],
            removed_requirements=[],
            uncertain_changes=[],
        )

    added_items: list[AddedRequirementChange] = []
    for item in draft.added_requirements:
        quote = item.evidence_quote.strip()
        if not quote or quote not in updated_request:
            raise EvidenceValidationError(
                f"Added change '{item.title}' failed exact evidence verification against updated request."
            )
        added_items.append(
            AddedRequirementChange(
                id=f"add-{len(added_items) + 1}",
                title=item.title.strip(),
                updated_text=item.updated_text.strip(),
                reason=item.reason.strip(),
                evidence_quote=quote,
                priority=item.priority,
                status=item.status,
            )
        )

    modified_items: list[ModifiedRequirementChange] = []
    for item in draft.modified_requirements:
        oq = item.original_evidence_quote.strip()
        uq = item.updated_evidence_quote.strip()
        if not oq or oq not in original_request:
            raise EvidenceValidationError(
                f"Modified change '{item.title}' failed exact original evidence verification."
            )
        if not uq or uq not in updated_request:
            raise EvidenceValidationError(
                f"Modified change '{item.title}' failed exact updated evidence verification."
            )
        if _normalize_phrase(oq) == _normalize_phrase(uq):
            raise EvidenceValidationError(
                f"Modified change '{item.title}' has identical original and updated evidence quotes."
            )
        modified_items.append(
            ModifiedRequirementChange(
                id=f"mod-{len(modified_items) + 1}",
                title=item.title.strip(),
                original_text=item.original_text.strip(),
                updated_text=item.updated_text.strip(),
                reason=item.reason.strip(),
                original_evidence_quote=oq,
                updated_evidence_quote=uq,
                priority=item.priority,
                status=item.status,
            )
        )

    removed_items: list[RemovedRequirementChange] = []
    for item in draft.removed_requirements:
        quote = item.evidence_quote.strip()
        if not quote or quote not in original_request:
            raise EvidenceValidationError(
                f"Removed change '{item.title}' failed exact evidence verification against original request."
            )
        removed_items.append(
            RemovedRequirementChange(
                id=f"rem-{len(removed_items) + 1}",
                title=item.title.strip(),
                original_text=item.original_text.strip(),
                reason=item.reason.strip(),
                evidence_quote=quote,
                priority=item.priority,
                status=item.status,
            )
        )

    uncertain_items: list[UncertainScopeChange] = []
    for item in draft.uncertain_changes:
        oq = item.original_evidence_quote.strip()
        uq = item.updated_evidence_quote.strip()
        if oq and oq not in original_request:
            raise EvidenceValidationError(
                "Uncertain change failed exact original evidence verification."
            )
        if uq and uq not in updated_request:
            raise EvidenceValidationError(
                "Uncertain change failed exact updated evidence verification."
            )
        uncertain_items.append(
            UncertainScopeChange(
                id=f"unc-chg-{len(uncertain_items) + 1}",
                description=item.description.strip(),
                original_evidence_quote=oq,
                updated_evidence_quote=uq,
                reason=item.reason.strip(),
                priority=item.priority,
            )
        )

    no_changes = (
        len(added_items) == 0
        and len(modified_items) == 0
        and len(removed_items) == 0
        and len(uncertain_items) == 0
    )
    impact = _compute_overall_impact(added_items, modified_items, removed_items, uncertain_items)

    return ScopeCompareResponse(
        original_request=original_request,
        updated_request=updated_request,
        analysis_mode="mock" if is_mock else provider_name,
        is_mock=is_mock,
        no_changes_detected=no_changes,
        message=(
            "No concrete scope changes detected between the original and updated requests."
            if no_changes
            else f"Detected {len(added_items)} added, {len(modified_items)} modified, "
            f"{len(removed_items)} removed, and {len(uncertain_items)} uncertain scope change(s)."
        ),
        language_metadata=language_meta,
        summary=ScopeSummary(
            added_count=len(added_items),
            modified_count=len(modified_items),
            removed_count=len(removed_items),
            uncertain_count=len(uncertain_items),
            overall_impact=impact,
        ),
        added_requirements=added_items,
        modified_requirements=modified_items,
        removed_requirements=removed_items,
        uncertain_changes=uncertain_items,
    )
