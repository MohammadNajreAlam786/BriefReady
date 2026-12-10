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


CONFIRMED_RULES: list[tuple[str, list[str], str]] = [
    (
        "Website development",
        [r"\bwebsites?\b", r"\bweb\s*sites?\b", r"\blanding\s+pages?\b", r"\bweb\s*apps?\b"],
        "The request explicitly mentions building a website.",
    ),
    (
        "Mobile application",
        [r"\bmobile\s*apps?\b", r"\bmobile\s+applications?\b", r"\bios\s+app\b", r"\bandroid\s+app\b"],
        "The request explicitly targets a mobile application.",
    ),
    (
        "Homepage",
        [r"\bhome\s*page\b", r"\bhomepage\b"],
        "A homepage is explicitly requested in the project scope.",
    ),
    (
        "Menu page",
        [r"\bmenu\s*page\b", r"\b(?<!navigation\s)(?<!dropdown\s)menus?\b"],
        "A menu page or menu section is explicitly requested.",
    ),
    (
        "Online table booking",
        [
            r"\bonline\s+table\s+booking\b",
            r"\btable\s+booking\b",
            r"\btable\s+reservations?\b",
            r"\bonline\s+booking\b",
            r"\bclass\s+booking\b",
            r"\bbooking\s+system\b",
            r"\breservations?\b",
        ],
        "Online booking or reservation functionality is explicitly requested.",
    ),
    (
        "Mobile compatibility",
        [
            r"\bmobile\s+compatib(?:ility|le)\b",
            r"\bmobile[- ]friendly\b",
            r"\bresponsive(?:\s+design)?\b",
        ],
        "Mobile compatibility or responsive behavior is explicitly requested.",
    ),
    (
        "Contact form",
        [r"\bcontact\s*forms?\b", r"\binquiry\s*forms?\b"],
        "A contact or inquiry form is explicitly requested.",
    ),
    (
        "E-commerce storefront",
        [r"\be-?commerce\b", r"\bonline\s*stores?\b", r"\bshopping\s*carts?\b"],
        "The request explicitly calls for e-commerce or online store functionality.",
    ),
    (
        "Product catalog",
        [r"\bproduct\s*catalogs?\b"],
        "A product catalog is explicitly requested.",
    ),
    (
        "Payment integration",
        [r"\bpayments?\s*integration\b", r"\bpayment\s*gateways?\b", r"\bcheckout\b", r"\bstripe\b", r"\bpaypal\b"],
        "Payment processing or checkout capability is explicitly requested.",
    ),
    (
        "User authentication",
        [r"\buser\s+login\b", r"\blogin\b", r"\bsign\s*up\b", r"\bauthentication\b", r"\buser\s*accounts?\b"],
        "User account or authentication capability is explicitly requested.",
    ),
    (
        "Admin dashboard",
        [r"\badmin\s*dashboards?\b", r"\badmin\s*panels?\b", r"\bdashboards?\b", r"\bcms\b"],
        "An admin panel or dashboard is explicitly mentioned.",
    ),
    (
        "Push notifications",
        [r"\bpush\s+notifications?\b", r"\bnotifications?\b", r"\bpush\s*alerts?\b"],
        "Notification functionality is explicitly referenced.",
    ),
    (
        "About page",
        [r"\babout(?:\s+us)?\s*page\b"],
        "An About page is explicitly requested.",
    ),
    (
        "Services page",
        [r"\bservices?\s*page\b"],
        "A Services page is explicitly requested.",
    ),
    (
        "Blog section",
        [r"\bblog(?:\s+section|\s+page)?\b"],
        "A blog section or page is explicitly requested.",
    ),
    (
        "Gallery",
        [r"\b(?:photo|image)\s+gallery\b", r"\bgallery\s*page\b", r"\bgallery\b"],
        "A visual gallery is explicitly requested.",
    ),
]


UNCLEAR_RULES: list[tuple[str, list[str], str]] = [
    (
        "Modern design",
        [r"\bmodern\b"],
        "'Modern' is subjective and could imply minimalist layout, animations, or specific UI patterns. Visual references are needed.",
    ),
    (
        "Attractive design",
        [r"\battractive(?:\s+design)?\b"],
        "Aesthetic expectations are subjective and require concrete visual examples and style direction.",
    ),
    (
        "Subjective visual quality",
        [r"\bclean\b", r"\bnice\b", r"\bsleek\b", r"\bprofessional\b"],
        "Subjective visual adjectives must be translated into concrete layout and style expectations.",
    ),
    (
        "Unclear delivery timeline",
        [r"\bquickly\b", r"\bfast\b", r"\basap\b", r"\bsoon\b", r"\burgent\b"],
        "Relative urgency does not specify a target launch date, milestone schedule, or delivery deadline.",
    ),
    (
        "Unspecified usability expectations",
        [r"\buser-friendly\b", r"\bsimple\b", r"\beasy\s*to\s*use\b", r"\bintuitive\b"],
        "Usability expectations require concrete user flows, accessibility targets, and UX criteria.",
    ),
    (
        "Unspecified scale or performance",
        [r"\bscalable\b", r"\bsecure\b", r"\bhigh\s*performance\b"],
        "Expected traffic volume, security requirements, and performance benchmarks are not quantified.",
    ),
]


def _extract_confirmed_requirements(request_text: str) -> list[ConfirmedRequirement]:
    """Extract all explicitly stated requirements with verbatim quotes."""
    confirmed: list[ConfirmedRequirement] = []
    for title, patterns, explanation in CONFIRMED_RULES:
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
    return confirmed


def _extract_unclear_requirements(request_text: str) -> list[UnclearRequirement]:
    """Extract subjective, ambiguous, or unbounded terms with verbatim wording."""
    unclear: list[UnclearRequirement] = []
    for requirement, patterns, why_needed in UNCLEAR_RULES:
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
                    "The request outlines desired items without detailed functional "
                    "specifications, edge cases, or measurable constraints."
                ),
            )
        )
    return unclear


def _build_missing_information(
    request_text: str,
    confirmed: list[ConfirmedRequirement],
    explicit_deadline: str | None,
    explicit_budget: str | None,
) -> list[MissingInformation]:
    """Identify essential missing decisions based on confirmed items and omissions."""
    missing: list[MissingInformation] = []
    confirmed_titles = {item.title for item in confirmed}

    has_page_count = _find_exact_quote(
        request_text,
        [r"\b\d+\s+pages?\b", r"\bsingle[- ]page\b", r"\bone[- ]page\b"],
    )
    if "Website development" in confirmed_titles and not has_page_count:
        missing.append(
            MissingInformation(
                id=f"miss-{len(missing) + 1}",
                missing_decision="Number of pages",
                why_it_matters="Total page count and complete site structure determine design, content, and build scope.",
                suggested_clarification="Which complete set of pages is required beyond what was mentioned?",
            )
        )

    if not explicit_deadline:
        missing.append(
            MissingInformation(
                id=f"miss-{len(missing) + 1}",
                missing_decision="Exact deadline",
                why_it_matters="A concrete target date is required to plan milestones and confirm feasibility.",
                suggested_clarification="What is your target launch date or hard deadline?",
            )
        )

    if not explicit_budget:
        missing.append(
            MissingInformation(
                id=f"miss-{len(missing) + 1}",
                missing_decision="Budget and constraints",
                why_it_matters="Budget and operational constraints determine feasible scope and third-party service options.",
                suggested_clarification="Do you have a target budget range or specific technical constraints?",
            )
        )

    missing.extend(
        [
            MissingInformation(
                id="miss-tmp",
                missing_decision="Content provider",
                why_it_matters="Knowing who supplies copy, images, and branding prevents project bottlenecks.",
                suggested_clarification="Will you provide all text, logos, and images, or is content creation needed?",
            ),
            MissingInformation(
                id="miss-tmp",
                missing_decision="Design references and UX expectations",
                why_it_matters=(
                    "Reference examples and UX expectations align visual style, layout "
                    "structure, and user interaction flows before design work begins."
                ),
                suggested_clarification=(
                    "Can you share 2-3 reference websites or products you like, along with "
                    "any layout, navigation, or user experience expectations?"
                ),
            ),
        ]
    )

    if "Contact form" in confirmed_titles:
        missing.append(
            MissingInformation(
                id="miss-tmp",
                missing_decision="Contact form fields",
                why_it_matters="Form inputs, validation, spam protection, and submission destination define implementation scope.",
                suggested_clarification="What fields should the contact form collect, and where should submissions be sent?",
            )
        )

    if "Online table booking" in confirmed_titles:
        missing.append(
            MissingInformation(
                id="miss-tmp",
                missing_decision="Booking workflow and rules",
                why_it_matters="Booking rules such as time slots, capacity limits, confirmations, and cancellations shape system logic.",
                suggested_clarification="How should booking availability, party sizes, and confirmation notifications work?",
            )
        )

    missing.append(
        MissingInformation(
            id="miss-tmp",
            missing_decision="Acceptance criteria",
            why_it_matters="Clear completion criteria prevent scope ambiguity at final handoff.",
            suggested_clarification="What must be verified for you to consider the project complete?",
        )
    )

    # Guard against accidental duplicate or overlapping missing-information categories
    deduped: list[MissingInformation] = []
    seen_keys: set[str] = set()
    for item in missing:
        normalized = " ".join(item.missing_decision.lower().split())
        semantic_key = (
            "design-references-ux"
            if "design reference" in normalized or "ux expectation" in normalized
            else normalized
        )
        if semantic_key in seen_keys:
            continue
        seen_keys.add(semantic_key)
        item.id = f"miss-{len(deduped) + 1}"
        deduped.append(item)

    return deduped


def _build_project_brief(
    confirmed: list[ConfirmedRequirement],
    explicit_deadline: str | None,
    explicit_budget: str | None,
) -> ProjectBrief:
    """Construct an editable brief strictly grounded in extracted request facts."""
    if not confirmed:
        return ProjectBrief(
            project_overview=TBC,
            project_objectives=TBC,
            scope_of_work=TBC,
            deliverables=TBC,
            features=TBC,
            constraints=f"Mentioned in request: \"{explicit_budget}\"" if explicit_budget else TBC,
            timeline=f"Mentioned in request: \"{explicit_deadline}\"" if explicit_deadline else TBC,
            responsibilities=TBC,
            acceptance_criteria=TBC,
        )

    confirmed_titles = ", ".join(item.title for item in confirmed)
    features_lines = "\n".join(
        f"- {item.title} (\"{item.original_quote}\")" for item in confirmed
    )

    return ProjectBrief(
        project_overview=f"Project request covering: {confirmed_titles}.",
        project_objectives=TBC,
        scope_of_work=(
            f"Explicitly requested scope items: {confirmed_titles}. "
            "Exact boundaries and unmentioned details remain to be confirmed."
        ),
        deliverables=f"{confirmed_titles} (exact deliverable format to be confirmed)",
        features=features_lines,
        constraints=f"Mentioned in request: \"{explicit_budget}\"" if explicit_budget else TBC,
        timeline=f"Mentioned in request: \"{explicit_deadline}\"" if explicit_deadline else TBC,
        responsibilities=TBC,
        acceptance_criteria=TBC,
    )


def _build_checklist_and_questions(
    confirmed: list[ConfirmedRequirement],
) -> tuple[list[ChecklistItem], list[ClientQuestion]]:
    """Generate readiness checklist items and prioritized clarification questions."""
    confirmed_titles = {item.title for item in confirmed}

    checklist = [
        ChecklistItem(id="chk-1", text="Confirm complete scope and final page/feature list", completed=False),
        ChecklistItem(id="chk-2", text="Agree on target launch date and budget constraints", completed=False),
        ChecklistItem(id="chk-3", text="Confirm content ownership and collect visual references", completed=False),
    ]

    if "Contact form" in confirmed_titles:
        checklist.append(
            ChecklistItem(
                id=f"chk-{len(checklist) + 1}",
                text="Define contact form fields and submission routing",
                completed=False,
            )
        )

    if "Online table booking" in confirmed_titles:
        checklist.append(
            ChecklistItem(
                id=f"chk-{len(checklist) + 1}",
                text="Confirm online booking rules, availability slots, and notifications",
                completed=False,
            )
        )

    checklist.append(
        ChecklistItem(
            id=f"chk-{len(checklist) + 1}",
            text="Document measurable acceptance criteria before build begins",
            completed=False,
        )
    )

    questions = [
        ClientQuestion(
            id="q-1",
            question="What is your target launch date or exact deadline?",
            priority="High",
        ),
        ClientQuestion(
            id="q-2",
            question="Are there any additional pages or features needed beyond those mentioned in your request?",
            priority="High",
        ),
    ]

    if "Contact form" in confirmed_titles:
        questions.append(
            ClientQuestion(
                id=f"q-{len(questions) + 1}",
                question="What specific fields should the contact form include, and where should submissions be delivered?",
                priority="High",
            )
        )

    if "Online table booking" in confirmed_titles:
        questions.append(
            ClientQuestion(
                id=f"q-{len(questions) + 1}",
                question="How should online table booking handle time slots, party sizes, capacity limits, and confirmations?",
                priority="High",
            )
        )

    questions.extend(
        [
            ClientQuestion(
                id="q-tmp",
                question="Who will provide the written content, imagery, and any existing branding assets?",
                priority="Medium",
            ),
            ClientQuestion(
                id="q-tmp",
                question="Could you share 2-3 reference examples that reflect the style you have in mind?",
                priority="Medium",
            ),
            ClientQuestion(
                id="q-tmp",
                question="What are your acceptance criteria for considering the project complete?",
                priority="Low",
            ),
        ]
    )

    for index, item in enumerate(questions, start=1):
        item.id = f"q-{index}"

    return checklist, questions


def generate_mock_analysis(request_text: str) -> AnalyzeResponse:
    """Generate a deterministic Stage 1 mock analysis grounded strictly in `request_text`."""
    confirmed = _extract_confirmed_requirements(request_text)
    unclear = _extract_unclear_requirements(request_text)

    explicit_deadline = _find_exact_quote(
        request_text,
        [
            r"\b(?:by|before)\s+(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+\d{1,2}\b",
            r"\bin\s+\d+\s+(?:days?|weeks?|months?)\b",
            r"\bdeadline\s*(?:is|:)\s*[^.,;]+",
        ],
    )
    explicit_budget = _find_exact_quote(
        request_text,
        [
            r"\$\s?\d[\d,]*(?:\.\d{2})?",
            r"\bbudget\s*(?:of|is|:)\s*[^.,;]+",
        ],
    )

    missing = _build_missing_information(
        request_text=request_text,
        confirmed=confirmed,
        explicit_deadline=explicit_deadline,
        explicit_budget=explicit_budget,
    )
    brief = _build_project_brief(
        confirmed=confirmed,
        explicit_deadline=explicit_deadline,
        explicit_budget=explicit_budget,
    )
    checklist, questions = _build_checklist_and_questions(confirmed)

    return AnalyzeResponse(
        original_request=request_text,
        analysis_mode="mock_stage_1",
        is_mock=True,
        confirmed_requirements=confirmed,
        unclear_requirements=unclear,
        missing_information=missing,
        project_brief=brief,
        deliverables_checklist=checklist,
        client_questions=questions,
    )
