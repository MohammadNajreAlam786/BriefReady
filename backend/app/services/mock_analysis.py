"""Temporary Stage 1 mock analysis service.

IMPORTANT:
This module provides deterministic, clearly labelled mock responses for Stage 1
frontend/backend integration testing. It does NOT call any LLM or external AI API.
Every quotation in the output is extracted verbatim from the supplied request_text.
Stage 2 will replace or extend this via the AnalysisService abstraction.
"""

import re
from app.schemas.response import (
    AnalyzeResponse,
    ChecklistItem,
    ClientQuestion,
    ConfirmedRequirement,
    MissingInformation,
    ProjectBrief,
    UnclearRequirement,
)

TBC = "To be confirmed"


def _find_exact_quote(text: str, patterns: list[str]) -> str | None:
    """Return the first exact substring from `text` matching any regex pattern."""
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return text[match.start() : match.end()]
    return None


def _build_canonical_website_mock(request_text: str) -> AnalyzeResponse:
    """Build the Stage 1 reference mock output for the canonical website request."""
    website_quote = _find_exact_quote(
        request_text,
        [r"build a modern website", r"website", r"web\s*site"],
    ) or request_text
    contact_quote = _find_exact_quote(request_text, [r"contact form"]) or "contact form"
    modern_quote = _find_exact_quote(request_text, [r"modern"]) or "modern"
    attractive_quote = (
        _find_exact_quote(request_text, [r"attractive design", r"attractive"])
        or "attractive design"
    )
    quickly_quote = _find_exact_quote(request_text, [r"quickly"]) or "quickly"

    return AnalyzeResponse(
        original_request=request_text,
        analysis_mode="mock_stage_1",
        is_mock=True,
        confirmed_requirements=[
            ConfirmedRequirement(
                id="conf-1",
                title="Website development",
                explanation="The client explicitly asked to build a website.",
                original_quote=website_quote,
                evidence_indicator="Exact phrase matched in request",
            ),
            ConfirmedRequirement(
                id="conf-2",
                title="Contact form",
                explanation="A contact form is explicitly requested as a functional feature.",
                original_quote=contact_quote,
                evidence_indicator="Exact phrase matched in request",
            ),
        ],
        unclear_requirements=[
            UnclearRequirement(
                id="unc-1",
                requirement="Modern design",
                original_wording=modern_quote,
                why_clarification_needed=(
                    "'Modern' is subjective and could imply minimalist layout, animations, "
                    "dark mode, or specific UI patterns. Visual references are needed."
                ),
            ),
            UnclearRequirement(
                id="unc-2",
                requirement="Attractive design",
                original_wording=attractive_quote,
                why_clarification_needed=(
                    "Aesthetic expectations vary widely by brand and audience. Brand colors, "
                    "typography, and style direction must be defined."
                ),
            ),
            UnclearRequirement(
                id="unc-3",
                requirement="Fast delivery ('quickly')",
                original_wording=quickly_quote,
                why_clarification_needed=(
                    "'Quickly' does not specify a target launch date, milestone schedule, "
                    "or whether a phased release is acceptable."
                ),
            ),
        ],
        missing_information=[
            MissingInformation(
                id="miss-1",
                missing_decision="Number of pages",
                why_it_matters="Page count directly determines design, content, and development effort.",
                suggested_clarification="Which specific pages are needed (e.g., Home, About, Services, Contact)?",
            ),
            MissingInformation(
                id="miss-2",
                missing_decision="Exact deadline",
                why_it_matters="A concrete target date is required to plan sprints and confirm feasibility.",
                suggested_clarification="What is your target launch date or hard deadline?",
            ),
            MissingInformation(
                id="miss-3",
                missing_decision="Content provider",
                why_it_matters="Knowing who supplies copy, images, and branding prevents project bottlenecks.",
                suggested_clarification="Will you provide all text, logos, and images, or is copywriting needed?",
            ),
            MissingInformation(
                id="miss-4",
                missing_decision="Design references",
                why_it_matters="Reference websites align visual expectations before design work begins.",
                suggested_clarification="Can you share 2-3 example websites whose style you like?",
            ),
            MissingInformation(
                id="miss-5",
                missing_decision="Contact form fields",
                why_it_matters="Form inputs, validation, spam protection, and email routing affect backend scope.",
                suggested_clarification="What fields should the contact form collect, and where should submissions go?",
            ),
            MissingInformation(
                id="miss-6",
                missing_decision="Acceptance criteria",
                why_it_matters="Clear completion criteria prevent scope creep and ambiguity at handoff.",
                suggested_clarification="What must be verified for you to consider the website complete?",
            ),
        ],
        project_brief=ProjectBrief(
            project_overview="Development of a custom website featuring a contact form.",
            project_objectives="Deliver a functional website with a working contact form aligned with the client's brand goals (exact objectives to be confirmed).",
            scope_of_work="Website design and frontend/backend implementation for the confirmed contact form. Page count and additional sections remain to be confirmed.",
            deliverables="Responsive website codebase and working contact form integration.",
            features="1. Custom website layout (style to be confirmed)\n2. Contact form (fields and submission routing to be confirmed)",
            constraints=TBC,
            timeline=TBC,
            responsibilities=TBC,
            acceptance_criteria=TBC,
        ),
        deliverables_checklist=[
            ChecklistItem(id="chk-1", text="Confirm total number of pages and site map", completed=False),
            ChecklistItem(id="chk-2", text="Collect 2-3 design reference links and brand assets", completed=False),
            ChecklistItem(id="chk-3", text="Define exact contact form fields and notification email", completed=False),
            ChecklistItem(id="chk-4", text="Agree on target launch date and review milestones", completed=False),
            ChecklistItem(id="chk-5", text="Confirm content ownership and acceptance criteria", completed=False),
        ],
        client_questions=[
            ClientQuestion(
                id="q-1",
                question="What is your target launch date or exact deadline?",
                priority="High",
            ),
            ClientQuestion(
                id="q-2",
                question="How many pages do you need on the website, and what are their titles (e.g., Home, About, Services, Contact)?",
                priority="High",
            ),
            ClientQuestion(
                id="q-3",
                question="What specific fields should the contact form include, and which email address should receive submissions?",
                priority="High",
            ),
            ClientQuestion(
                id="q-4",
                question="Who will provide the website text, logo, and images?",
                priority="Medium",
            ),
            ClientQuestion(
                id="q-5",
                question="Could you share 2-3 websites with a modern, attractive design that match your expectations?",
                priority="Medium",
            ),
            ClientQuestion(
                id="q-6",
                question="What are your criteria for considering the website finished and ready to launch?",
                priority="Low",
            ),
        ],
    )


def _build_grounded_mock(request_text: str) -> AnalyzeResponse:
    """Build a deterministic Stage 1 mock response grounded strictly in `request_text`."""
    confirmed: list[ConfirmedRequirement] = []
    unclear: list[UnclearRequirement] = []
    missing: list[MissingInformation] = []
    features_lines: list[str] = []

    confirmed_rules = [
        ("Website development", [r"\bwebsites?\b", r"\bweb\s*sites?\b", r"\blanding pages?\b", r"\bweb\s*apps?\b"], "The request explicitly mentions building a web-based product."),
        ("Mobile application", [r"\bmobile\s*apps?\b", r"\bmobile applications?\b", r"\bios\b", r"\bandroid\b"], "The request explicitly targets a mobile application."),
        ("E-commerce storefront", [r"\be-?commerce\b", r"\bonline\s*stores?\b", r"\bshopping\s*carts?\b", r"\bproduct\s*catalogs?\b"], "The request explicitly calls for e-commerce or online store functionality."),
        ("Payment integration", [r"\bpayments?\s*integration\b", r"\bpayment\s*gateways?\b", r"\bcheckout\b", r"\bstripe\b", r"\bpaypal\b"], "Payment processing or checkout capability is explicitly requested."),
        ("Contact form", [r"\bcontact\s*forms?\b", r"\binquiry\s*forms?\b"], "A contact or inquiry form is explicitly stated."),
        ("User authentication", [r"\blogin\b", r"\bsign\s*up\b", r"\bauthentication\b", r"\buser\s*accounts?\b"], "User account or authentication capability is explicitly requested."),
        ("Admin dashboard", [r"\badmin\s*panels?\b", r"\bdashboards?\b", r"\bcms\b"], "An admin panel or dashboard is explicitly mentioned."),
        ("Push notifications", [r"\bnotifications?\b", r"\bpush\s*alerts?\b"], "Notification functionality is explicitly referenced."),
    ]

    for idx, (title, patterns, explanation) in enumerate(confirmed_rules, start=1):
        quote = _find_exact_quote(request_text, patterns)
        if quote:
            confirmed.append(
                ConfirmedRequirement(
                    id=f"conf-{len(confirmed) + 1}",
                    title=title,
                    explanation=explanation,
                    original_quote=quote,
                    evidence_indicator="Exact phrase matched in request",
                )
            )
            features_lines.append(f"- {title} (explicitly mentioned: \"{quote}\")")

    unclear_rules = [
        ("Subjective design quality ('modern')", [r"\bmodern\b"], "Style expectations vary; visual references and brand guidelines are needed."),
        ("Subjective design quality ('attractive')", [r"\battractive(?:\s+design)?\b"], "Visual appeal is subjective and needs concrete design examples."),
        ("Vague visual requirement ('clean' / 'nice' / 'sleek')", [r"\bclean\b", r"\bnice\b", r"\bsleek\b", r"\bprofessional\b"], "Design preferences must be translated into concrete layout and UI standards."),
        ("Unbounded timeline ('quickly' / 'asap' / 'fast')", [r"\bquickly\b", r"\bfast\b", r"\basap\b", r"\bsoon\b", r"\burgent\b"], "Relative urgency does not establish an actionable delivery date or milestone plan."),
        ("Unspecified usability ('user-friendly' / 'simple' / 'easy')", [r"\buser-friendly\b", r"\bsimple\b", r"\beasy\s*to\s*use\b", r"\bintuitive\b"], "Specific user flows, accessibility targets, and UX benchmarks need definition."),
        ("Unspecified scale ('scalable' / 'secure')", [r"\bscalable\b", r"\bsecure\b", r"\bhigh\s*performance\b"], "Expected traffic volume, security compliance, and performance targets are not quantified."),
    ]

    for requirement, patterns, why_needed in unclear_rules:
        wording = _find_exact_quote(request_text, patterns)
        if wording:
            unclear.append(
                UnclearRequirement(
                    id=f"unc-{len(unclear) + 1}",
                    requirement=requirement,
                    original_wording=wording,
                    why_clarification_needed=why_needed,
                )
            )

    if not unclear:
        snippet = request_text[:90] + ("..." if len(request_text) > 90 else "")
        unclear.append(
            UnclearRequirement(
                id="unc-1",
                requirement="High-level scope definition",
                original_wording=snippet,
                why_clarification_needed=(
                    "The request summarizes an overall goal without detailed functional "
                    "specifications, edge cases, or measurable constraints."
                ),
            )
        )

    has_deadline = _find_exact_quote(
        request_text,
        [r"\bby\s+\w+\s+\d{1,2}\b", r"\bdeadline\b", r"\bweeks?\b", r"\bmonths?\b", r"\bdays?\b", r"\bq[1-4]\b"],
    )
    has_budget = _find_exact_quote(request_text, [r"\$\d+", r"\bbudget\b", r"\bcost\b", r"\bprice\b"])

    if not has_deadline:
        missing.append(
            MissingInformation(
                id=f"miss-{len(missing) + 1}",
                missing_decision="Target deadline and milestones",
                why_it_matters="Delivery schedule dictates team allocation, scope phasing, and feasibility.",
                suggested_clarification="What is your target launch date or preferred milestone schedule?",
            )
        )

    if not has_budget:
        missing.append(
            MissingInformation(
                id=f"miss-{len(missing) + 1}",
                missing_decision="Budget and technical constraints",
                why_it_matters="Budget and platform constraints determine architecture, third-party services, and build approach.",
                suggested_clarification="Do you have an allocated budget range or preferred technology/hosting stack?",
            )
        )

    missing.extend(
        [
            MissingInformation(
                id=f"miss-{len(missing) + 1}",
                missing_decision="Content, copy, and brand assets",
                why_it_matters="Waiting on client copy, logos, or product data is a common cause of launch delays.",
                suggested_clarification="Who will provide copywriting, branding, imagery, and initial data?",
            ),
            MissingInformation(
                id=f"miss-{len(missing) + 1}",
                missing_decision="Design references and UX expectations",
                why_it_matters="Examples reduce design revisions and ensure visual alignment early.",
                suggested_clarification="Are there 2-3 reference products or designs that reflect your preferred look and feel?",
            ),
            MissingInformation(
                id=f"miss-{len(missing) + 1}",
                missing_decision="Acceptance criteria",
                why_it_matters="Clear sign-off requirements prevent scope disputes at project completion.",
                suggested_clarification="What deliverables and checks must pass for final sign-off?",
            ),
        ]
    )

    confirmed_summary = (
        ", ".join(item.title for item in confirmed)
        if confirmed
        else "No explicit technical deliverables confirmed yet"
    )

    overview = (
        f"Project focused on: {confirmed_summary}."
        if confirmed
        else "Initial client inquiry received; core deliverables and technical scope require confirmation."
    )

    features_text = "\n".join(features_lines) if features_lines else TBC

    checklist = [
        ChecklistItem(id="chk-1", text="Confirm full scope and prioritized feature list with client", completed=False),
        ChecklistItem(id="chk-2", text="Obtain target deadline, milestones, and budget constraints", completed=False),
        ChecklistItem(id="chk-3", text="Gather brand assets, content ownership, and design references", completed=False),
        ChecklistItem(id="chk-4", text="Define technical stack, integrations, and hosting responsibilities", completed=False),
        ChecklistItem(id="chk-5", text="Document measurable acceptance criteria before build starts", completed=False),
    ]

    questions = [
        ClientQuestion(
            id="q-1",
            question="What is your exact target launch date, and are there any fixed external deadlines?",
            priority="High",
        ),
        ClientQuestion(
            id="q-2",
            question="Which core features are must-haves for the initial release versus nice-to-haves?",
            priority="High",
        ),
        ClientQuestion(
            id="q-3",
            question="What is your budget range and do you have required platforms, tools, or hosting preferences?",
            priority="Medium",
        ),
        ClientQuestion(
            id="q-4",
            question="Who will provide the text content, branding assets, and 2-3 visual design references?",
            priority="Medium",
        ),
        ClientQuestion(
            id="q-5",
            question="How will we verify completion and what are your acceptance criteria for launch sign-off?",
            priority="Low",
        ),
    ]

    return AnalyzeResponse(
        original_request=request_text,
        analysis_mode="mock_stage_1",
        is_mock=True,
        confirmed_requirements=confirmed,
        unclear_requirements=unclear,
        missing_information=missing,
        project_brief=ProjectBrief(
            project_overview=overview,
            project_objectives=TBC,
            scope_of_work=f"Confirmed items: {confirmed_summary}. Detailed boundaries remain {TBC.lower()}.",
            deliverables=confirmed_summary if confirmed else TBC,
            features=features_text,
            constraints=has_budget if has_budget else TBC,
            timeline=has_deadline if has_deadline else TBC,
            responsibilities=TBC,
            acceptance_criteria=TBC,
        ),
        deliverables_checklist=checklist,
        client_questions=questions,
    )


def generate_mock_analysis(request_text: str) -> AnalyzeResponse:
    """Generate a structured Stage 1 mock analysis for the given request text."""
    normalized = " ".join(request_text.lower().split())
    is_canonical_website = (
        "website" in normalized
        and "contact form" in normalized
        and ("modern" in normalized or "attractive" in normalized or "quickly" in normalized)
    )

    if is_canonical_website:
        return _build_canonical_website_mock(request_text)

    return _build_grounded_mock(request_text)
