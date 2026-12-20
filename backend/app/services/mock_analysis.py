"""Deterministic mock analysis engine supporting multilingual inputs and project templates.

IMPORTANT:
Every quotation (`original_quote`, `original_wording`) is extracted verbatim
from `request_text` without translation or rewriting.
"""

import re
from app.schemas.response import (
    AnalyzeResponse,
    ChecklistItem,
    ClientQuestion,
    ConfirmedRequirement,
    LanguageMetadata,
    MissingInformation,
    ProjectBrief,
    TemplateBriefResult,
    UnclearRequirement,
)
from app.services.language_service import (
    detect_language,
    get_tbc,
    get_text,
    resolve_output_language,
)
from app.services.template_registry import (
    TEMPLATE_DEFINITIONS,
    build_grounded_template_fields,
    suggest_project_template,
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
        [
            r"\bwebsites?\b",
            r"\bweb\s*sites?\b",
            r"\blanding\s+pages?\b",
            r"\bweb\s*apps?\b",
            r"वेबसाइट",
            r"వెబ్[‌\u200c]?సైట్",
            r"\bsitio\s+web\b",
            r"\bpágina\s+web\b",
            r"\bsite\s+web\b",
        ],
        "The request explicitly mentions building a website.",
    ),
    (
        "Mobile application",
        [
            r"\bmobile\s*apps?\b",
            r"\bmobile\s+applications?\b",
            r"\bios\s+app\b",
            r"\bandroid\s+app\b",
            r"मोबाइल\s*ऐप",
            r"మొబైల్\s*యాప్",
            r"\baplicación\s+móvil\b",
            r"\bapplication\s+mobile\b",
        ],
        "The request explicitly targets a mobile application.",
    ),
    (
        "Homepage",
        [
            r"\bhome\s*page\b",
            r"\bhomepage\b",
            r"होम\s*पेज",
            r"హోమ్\s*పేజీ",
            r"\bpágina\s+de\s+inicio\b",
            r"\bpage\s+d'accueil\b",
        ],
        "A homepage is explicitly requested in the project scope.",
    ),
    (
        "Menu page",
        [
            r"\bmenu\s*page\b",
            r"\b(?<!navigation\s)(?<!dropdown\s)menus?\b",
            r"मेनू\s*पेज",
            r"మెనూ\s*పేజీ",
            r"\bpágina\s+de\s+menú\b",
            r"\bpage\s+menu\b",
        ],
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
            r"टेबल\s*बुकिंग",
            r"ऑनलाइन\s*बुकिंग",
            r"టేబుల్\s*బుకింగ్",
            r"ఆన్‌లైన్\s*బుకింగ్",
            r"\breservas?\s+en\s+línea\b",
            r"\bréservation\s+en\s+ligne\b",
        ],
        "Online booking or reservation functionality is explicitly requested.",
    ),
    (
        "Mobile compatibility",
        [
            r"\bmobile\s+compatib(?:ility|le)\b",
            r"\bmobile[- ]friendly\b",
            r"\bresponsive(?:\s+design)?\b",
            r"मोबाइल\s*कम्पैटिबल",
            r"మొబైల్\s*అనుకూలత",
            r"\bcompatible\s+con\s+móviles\b",
            r"\bcompatible\s+mobile\b",
        ],
        "Mobile compatibility or responsive behavior is explicitly requested.",
    ),
    (
        "Contact form",
        [
            r"\bcontact\s*forms?\b",
            r"\binquiry\s*forms?\b",
            r"संपर्क\s*फ़ॉर्म",
            r"संपर्क\s*फॉर्म",
            r"కాంటాక్ట్\s*ఫారమ్",
            r"\bformulario\s+de\s+contacto\b",
            r"\bformulaire\s+de\s+contact\b",
        ],
        "A contact or inquiry form is explicitly requested.",
    ),
    (
        "E-commerce storefront",
        [
            r"\be-?commerce\b",
            r"\bonline\s*stores?\b",
            r"\bshopping\s*carts?\b",
            r"ई-कॉमर्स",
            r"ऑनलाइन\s*स्टोर",
            r"ఆన్‌లైన్\s*స్టోర్",
            r"\btienda\s+en\s+línea\b",
            r"\bboutique\s+en\s+ligne\b",
        ],
        "The request explicitly calls for e-commerce or online store functionality.",
    ),
    (
        "Product catalog",
        [
            r"\bproduct\s*catalogs?\b",
            r"प्रोडक्ट\s*कैटलॉग",
            r"\bcatálogo\s+de\s+productos\b",
            r"\bcatalogue\s+de\s+produits\b",
        ],
        "A product catalog is explicitly requested.",
    ),
    (
        "Payment integration",
        [
            r"\bpayments?\s*integration\b",
            r"\bpayment\s*gateways?\b",
            r"\bcheckout\b",
            r"\bstripe\b",
            r"\bpaypal\b",
            r"पेमेंट\s*इंटीग्रेशन",
            r"చెల్లింపు\s*ఏకీకరణ",
            r"\bpasarela\s+de\s+pago\b",
            r"\bpaiement\s+en\s+ligne\b",
        ],
        "Payment processing or checkout capability is explicitly requested.",
    ),
    (
        "User authentication",
        [
            r"\buser\s+login\b",
            r"\blogin\b",
            r"\bsign\s*up\b",
            r"\bauthentication\b",
            r"\buser\s*accounts?\b",
            r"लॉगिन",
            r"లాగిన్",
            r"\binicio\s+de\s+sesión\b",
            r"\bconnexion\b",
        ],
        "User account or authentication capability is explicitly requested.",
    ),
    (
        "Admin dashboard",
        [
            r"\badmin\s*dashboards?\b",
            r"\badmin\s*panels?\b",
            r"\bdashboards?\b",
            r"\bcms\b",
            r"एडमिन\s*डैशबोर्ड",
            r"అడ్మిన్\s*డ్యాష్‌బోర్డ్",
            r"\bpanel\s+de\s+administración\b",
            r"\btableau\s+de\s+bord\b",
        ],
        "An admin panel or dashboard is explicitly mentioned.",
    ),
    (
        "Push notifications",
        [
            r"\bpush\s+notifications?\b",
            r"\bnotifications?\b",
            r"\bpush\s*alerts?\b",
            r"नोटिफिकेशन",
            r"నోటిఫికేషన్లు",
            r"\bnotificaciones\b",
            r"\bnotifications\b",
        ],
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
    (
        "AI/ML capability",
        [
            r"\bmachine\s*learning\b",
            r"\bdeep\s*learning\b",
            r"\bai\s*model\b",
            r"\bml\s*model\b",
            r"\bchatbot\b",
            r"\bclassification\b",
            r"\bprediction\b",
            r"\brag\b",
            r"\bnlp\b",
        ],
        "AI or machine learning capability is explicitly requested.",
    ),
    (
        "Dataset / input data",
        [r"\bdatasets?\b", r"\btraining\s*data\b"],
        "Input data or dataset handling is explicitly mentioned.",
    ),
    (
        "API integration",
        [r"\brest\s+api\b", r"\bapi\s+integration\b", r"\bwebhooks?\b"],
        "API or webhook integration is explicitly requested.",
    ),
]


UNCLEAR_RULES: list[tuple[str, list[str], str]] = [
    (
        "Modern design",
        [r"\bmodern\b", r"आधुनिक", r"ఆధునిక", r"\bmoderno\b", r"\bmoderne\b"],
        "'Modern' is subjective and could imply minimalist layout, animations, or specific UI patterns. Visual references are needed.",
    ),
    (
        "Attractive design",
        [r"\battractive(?:\s+design)?\b", r"आकर्षक", r"ఆకర్షణీయమైన", r"\batractivo\b", r"\battrayant\b"],
        "Aesthetic expectations are subjective and require concrete visual examples and style direction.",
    ),
    (
        "Subjective visual quality",
        [r"\bclean\b", r"\bnice\b", r"\bsleek\b", r"\bprofessional\b", r"अच्छा", r"సుందరమైన", r"మంచి"],
        "Subjective visual adjectives must be translated into concrete layout and style expectations.",
    ),
    (
        "Unclear delivery timeline",
        [r"\bquickly\b", r"\bfast\b", r"\basap\b", r"\bsoon\b", r"\burgent\b", r"जल्दी", r"త్వరగా", r"\brápido\b", r"\brapide\b"],
        "Relative urgency does not specify a target launch date, milestone schedule, or delivery deadline.",
    ),
    (
        "Unspecified usability expectations",
        [r"\buser-friendly\b", r"\bsimple\b", r"\beasy\s*to\s*use\b", r"\bintuitive\b", r"\bfácil\s+de\s+usar\b"],
        "Usability expectations require concrete user flows, accessibility targets, and UX criteria.",
    ),
    (
        "Unspecified scale or performance",
        [r"\bscalable\b", r"\bsecure\b", r"\bhigh\s*performance\b"],
        "Expected traffic volume, security requirements, and performance benchmarks are not quantified.",
    ),
]


def _extract_confirmed_requirements(
    request_text: str,
    output_lang: str = "en",
) -> list[ConfirmedRequirement]:
    """Extract all explicitly stated requirements with verbatim quotes."""
    confirmed: list[ConfirmedRequirement] = []
    indicator = get_text(output_lang, "confirmed_indicator")
    for title, patterns, explanation in CONFIRMED_RULES:
        quote = _find_exact_quote(request_text, patterns)
        if quote:
            confirmed.append(
                ConfirmedRequirement(
                    id=f"conf-{len(confirmed) + 1}",
                    title=title,
                    explanation=explanation,
                    original_quote=quote,
                    evidence_indicator=indicator,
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
        snippet = request_text[:120]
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
    output_lang: str = "en",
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
                id="miss-tmp",
                missing_decision=get_text(output_lang, "miss_pages"),
                why_it_matters=get_text(output_lang, "miss_pages_why"),
                suggested_clarification=get_text(output_lang, "miss_pages_q"),
            )
        )

    if not explicit_deadline:
        missing.append(
            MissingInformation(
                id="miss-tmp",
                missing_decision=get_text(output_lang, "miss_deadline"),
                why_it_matters=get_text(output_lang, "miss_deadline_why"),
                suggested_clarification=get_text(output_lang, "miss_deadline_q"),
            )
        )

    if not explicit_budget:
        missing.append(
            MissingInformation(
                id="miss-tmp",
                missing_decision=get_text(output_lang, "miss_budget"),
                why_it_matters=get_text(output_lang, "miss_budget_why"),
                suggested_clarification=get_text(output_lang, "miss_budget_q"),
            )
        )

    missing.extend(
        [
            MissingInformation(
                id="miss-tmp",
                missing_decision=get_text(output_lang, "miss_content"),
                why_it_matters=get_text(output_lang, "miss_content_why"),
                suggested_clarification=get_text(output_lang, "miss_content_q"),
            ),
            MissingInformation(
                id="miss-tmp",
                missing_decision=get_text(output_lang, "miss_design"),
                why_it_matters=get_text(output_lang, "miss_design_why"),
                suggested_clarification=get_text(output_lang, "miss_design_q"),
            ),
        ]
    )

    if "Contact form" in confirmed_titles:
        missing.append(
            MissingInformation(
                id="miss-tmp",
                missing_decision=get_text(output_lang, "miss_contact"),
                why_it_matters=get_text(output_lang, "miss_contact_why"),
                suggested_clarification=get_text(output_lang, "miss_contact_q"),
            )
        )

    if "Online table booking" in confirmed_titles:
        missing.append(
            MissingInformation(
                id="miss-tmp",
                missing_decision=get_text(output_lang, "miss_booking"),
                why_it_matters=get_text(output_lang, "miss_booking_why"),
                suggested_clarification=get_text(output_lang, "miss_booking_q"),
            )
        )

    missing.append(
        MissingInformation(
            id="miss-tmp",
            missing_decision=get_text(output_lang, "miss_acceptance"),
            why_it_matters=get_text(output_lang, "miss_acceptance_why"),
            suggested_clarification=get_text(output_lang, "miss_acceptance_q"),
        )
    )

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
    output_lang: str = "en",
) -> ProjectBrief:
    """Construct an editable brief strictly grounded in extracted request facts."""
    tbc_label = get_tbc(output_lang) if output_lang != "en" else TBC
    mentioned_prefix = get_text(output_lang, "mentioned_prefix")

    if not confirmed:
        return ProjectBrief(
            project_overview=tbc_label,
            project_objectives=tbc_label,
            scope_of_work=tbc_label,
            deliverables=tbc_label,
            features=tbc_label,
            constraints=f'{mentioned_prefix}"{explicit_budget}"' if explicit_budget else tbc_label,
            timeline=f'{mentioned_prefix}"{explicit_deadline}"' if explicit_deadline else tbc_label,
            responsibilities=tbc_label,
            acceptance_criteria=tbc_label,
        )

    confirmed_titles = ", ".join(item.title for item in confirmed)
    features_lines = "\n".join(
        f'- {item.title} ("{item.original_quote}")' for item in confirmed
    )

    return ProjectBrief(
        project_overview=f"{get_text(output_lang, 'overview_prefix')}{confirmed_titles}.",
        project_objectives=tbc_label,
        scope_of_work=(
            f"{get_text(output_lang, 'scope_prefix')}{confirmed_titles}."
            f"{get_text(output_lang, 'scope_suffix')}"
        ),
        deliverables=f"{confirmed_titles}{get_text(output_lang, 'deliverables_suffix')}",
        features=features_lines,
        constraints=f'{mentioned_prefix}"{explicit_budget}"' if explicit_budget else tbc_label,
        timeline=f'{mentioned_prefix}"{explicit_deadline}"' if explicit_deadline else tbc_label,
        responsibilities=tbc_label,
        acceptance_criteria=tbc_label,
    )


def _build_checklist_and_questions(
    confirmed: list[ConfirmedRequirement],
    output_lang: str = "en",
) -> tuple[list[ChecklistItem], list[ClientQuestion]]:
    """Generate readiness checklist items and prioritized clarification questions."""
    confirmed_titles = {item.title for item in confirmed}

    checklist = [
        ChecklistItem(id="chk-1", text=get_text(output_lang, "chk_scope"), completed=False),
        ChecklistItem(id="chk-2", text=get_text(output_lang, "chk_timeline"), completed=False),
        ChecklistItem(id="chk-3", text=get_text(output_lang, "chk_content"), completed=False),
    ]

    if "Contact form" in confirmed_titles:
        checklist.append(
            ChecklistItem(
                id="chk-tmp",
                text=get_text(output_lang, "chk_contact"),
                completed=False,
            )
        )

    if "Online table booking" in confirmed_titles:
        checklist.append(
            ChecklistItem(
                id="chk-tmp",
                text=get_text(output_lang, "chk_booking"),
                completed=False,
            )
        )

    checklist.append(
        ChecklistItem(
            id="chk-tmp",
            text=get_text(output_lang, "chk_acceptance"),
            completed=False,
        )
    )

    for index, item in enumerate(checklist, start=1):
        item.id = f"chk-{index}"

    questions = [
        ClientQuestion(id="q-tmp", question=get_text(output_lang, "q_deadline"), priority="High"),
        ClientQuestion(id="q-tmp", question=get_text(output_lang, "q_scope"), priority="High"),
    ]

    if "Contact form" in confirmed_titles:
        questions.append(
            ClientQuestion(id="q-tmp", question=get_text(output_lang, "q_contact"), priority="High")
        )

    if "Online table booking" in confirmed_titles:
        questions.append(
            ClientQuestion(id="q-tmp", question=get_text(output_lang, "q_booking"), priority="High")
        )

    questions.extend(
        [
            ClientQuestion(id="q-tmp", question=get_text(output_lang, "q_content"), priority="Medium"),
            ClientQuestion(id="q-tmp", question=get_text(output_lang, "q_design"), priority="Medium"),
            ClientQuestion(id="q-tmp", question=get_text(output_lang, "q_acceptance"), priority="Low"),
        ]
    )

    for index, item in enumerate(questions, start=1):
        item.id = f"q-{index}"

    return checklist, questions


def generate_mock_analysis(
    request_text: str,
    input_language: str = "auto",
    output_language: str = "en",
    project_type: str = "auto",
) -> AnalyzeResponse:
    """Generate a deterministic mock analysis grounded strictly in `request_text`."""
    lang_info = detect_language(request_text, requested_input=input_language)
    resolved_output_code, resolved_output_name = resolve_output_language(
        output_language, str(lang_info["detected_language"])
    )

    confirmed = _extract_confirmed_requirements(request_text, output_lang=resolved_output_code)
    unclear = _extract_unclear_requirements(request_text)

    explicit_deadline = _find_exact_quote(
        request_text,
        [
            r"\b(?:by|before)\s+(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+\d{1,2}\b",
            r"\bin\s+\d+\s+(?:days?|weeks?|months?)\b",
            r"\bdeadline\s*(?:is|:)\s*[^.,;]+",
            r"\b\d+\s+(?:सप्ताह|हफ्ते|महीने|दिन)\b",
            r"\b\d+\s+(?:వారాలు|రోజులు|నెలలు)\b",
        ],
    )
    explicit_budget = _find_exact_quote(
        request_text,
        [
            r"[$₹€£]\s?\d[\d,]*(?:\.\d{2})?",
            r"\bbudget\s*(?:of|is|:)\s*[^.,;]+",
        ],
    )

    missing = _build_missing_information(
        request_text=request_text,
        confirmed=confirmed,
        explicit_deadline=explicit_deadline,
        explicit_budget=explicit_budget,
        output_lang=resolved_output_code,
    )
    brief = _build_project_brief(
        confirmed=confirmed,
        explicit_deadline=explicit_deadline,
        explicit_budget=explicit_budget,
        output_lang=resolved_output_code,
    )
    checklist, questions = _build_checklist_and_questions(confirmed, output_lang=resolved_output_code)

    suggested_tpl, suggestion_reason = suggest_project_template(request_text)
    selected_tpl = suggested_tpl if project_type == "auto" else project_type
    tpl_fields = build_grounded_template_fields(
        category=selected_tpl,
        request_text=request_text,
        confirmed=confirmed,
        unclear=unclear,
        explicit_deadline=explicit_deadline,
        explicit_budget=explicit_budget,
        open_questions_count=len(questions),
        tbc_label=get_tbc(resolved_output_code) if resolved_output_code != "en" else TBC,
    )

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
        language_metadata=LanguageMetadata(
            input_language_requested=str(lang_info["input_language_requested"]),
            detected_language=str(lang_info["detected_language"]),
            detected_language_name=str(lang_info["detected_language_name"]),
            is_mixed_language=bool(lang_info["is_mixed_language"]),
            output_language=resolved_output_code,
            output_language_name=resolved_output_name,
            detection_method=str(lang_info["detection_method"]),
        ),
        template_analysis=TemplateBriefResult(
            selected_template=selected_tpl,
            suggested_template=suggested_tpl,
            suggestion_reason=suggestion_reason,
            template_label=str(TEMPLATE_DEFINITIONS[selected_tpl]["label"]),
            fields=tpl_fields,
        ),
    )
