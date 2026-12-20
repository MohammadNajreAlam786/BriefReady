"""Project-specific brief template registry and auto-suggestion engine."""

import re
from typing import Literal
from app.schemas.response import ConfirmedRequirement, ProjectTemplateInfo, TemplateFieldResult, UnclearRequirement

TemplateCategory = Literal["website", "mobile", "ecommerce", "ai_ml"]

TBC = "To be confirmed"

TEMPLATE_DEFINITIONS: dict[str, dict[str, object]] = {
    "website": {
        "id": "website",
        "label": "Website Development",
        "description": "Tailored for marketing websites, service sites, landing pages, and web portals.",
        "fields": [
            ("project_overview", "Project overview"),
            ("website_purpose", "Website purpose"),
            ("target_audience", "Target audience"),
            ("required_pages", "Required pages"),
            ("core_features", "Core features"),
            ("ui_ux_requirements", "UI/UX requirements"),
            ("responsive_requirements", "Responsive requirements"),
            ("integrations", "Integrations"),
            ("technical_requirements", "Technical requirements"),
            ("deliverables", "Deliverables"),
            ("timeline", "Timeline"),
            ("budget", "Budget"),
            ("open_questions", "Open questions"),
        ],
    },
    "mobile": {
        "id": "mobile",
        "label": "Mobile Application",
        "description": "Tailored for iOS, Android, and cross-platform mobile applications.",
        "fields": [
            ("application_overview", "Application overview"),
            ("target_platform", "Target platform (Android/iOS/Both)"),
            ("target_audience", "Target audience"),
            ("user_roles", "User roles"),
            ("core_features", "Core features"),
            ("screens_and_navigation", "Screens and navigation"),
            ("authentication", "Authentication"),
            ("notifications", "Notifications"),
            ("integrations", "Integrations"),
            ("technical_requirements", "Technical requirements"),
            ("deliverables", "Deliverables"),
            ("timeline", "Timeline"),
            ("budget", "Budget"),
            ("open_questions", "Open questions"),
        ],
    },
    "ecommerce": {
        "id": "ecommerce",
        "label": "E-commerce Platform",
        "description": "Tailored for online stores, product catalogs, checkout flows, and inventory.",
        "fields": [
            ("business_overview", "Business overview"),
            ("product_categories", "Product categories"),
            ("customer_functionality", "Customer functionality"),
            ("product_management", "Product management"),
            ("cart_and_checkout", "Cart and checkout"),
            ("payment_integration", "Payment integration"),
            ("order_management", "Order management"),
            ("inventory_management", "Inventory management"),
            ("admin_dashboard", "Admin dashboard"),
            ("shipping_and_delivery", "Shipping and delivery"),
            ("security_requirements", "Security requirements"),
            ("deliverables", "Deliverables"),
            ("timeline", "Timeline"),
            ("budget", "Budget"),
            ("open_questions", "Open questions"),
        ],
    },
    "ai_ml": {
        "id": "ai_ml",
        "label": "AI/ML Project",
        "description": "Tailored for machine learning models, LLM pipelines, datasets, and AI APIs.",
        "fields": [
            ("problem_statement", "Problem statement"),
            ("project_objective", "Project objective"),
            ("target_users", "Target users"),
            ("input_data", "Input data"),
            ("expected_outputs", "Expected outputs"),
            ("ai_ml_functionality", "AI/ML functionality"),
            ("model_requirements", "Model requirements"),
            ("dataset_requirements", "Dataset requirements"),
            ("evaluation_metrics", "Evaluation metrics"),
            ("api_integration_requirements", "API/integration requirements"),
            ("deployment_requirements", "Deployment requirements"),
            ("deliverables", "Deliverables"),
            ("timeline", "Timeline"),
            ("budget", "Budget"),
            ("open_questions", "Open questions"),
        ],
    },
}

CATEGORY_SIGNALS: dict[str, list[tuple[str, int]]] = {
    "ecommerce": [
        (r"\be-?commerce\b", 4),
        (r"\bonline\s*stores?\b|\bonline\s*shop\b|\btienda\b|\bboutique\b|ई-कॉमर्स|ऑनलाइन\s*स्टोर|ఆన్‌లైన్\s*స్టోర్", 4),
        (r"\bshopping\s*carts?\b|\bcarts?\b|\bcheckout\b", 3),
        (r"\bproduct\s*catalogs?\b|\binventory\b|\bshipping\b|\border\s*management\b", 3),
        (r"\bpayments?\s*integration\b|\bstripe\b|\bpaypal\b|\bpayment\s*gateways?\b", 2),
    ],
    "ai_ml": [
        (r"\bmachine\s*learning\b|\bdeep\s*learning\b|\bai\s*model\b|\bml\s*model\b|\bpredictive\b", 4),
        (r"\bdatasets?\b|\btraining\s*data\b|\baccuracy\b|\bf1\b|\bevaluation\s*metrics\b", 3),
        (r"\bllm\b|\brag\b|\bnlp\b|\bcomputer\s*vision\b|\brecommendation\s*engine\b|\bclassification\b|\bchatbot\b", 3),
        (r"\bai\b|\bml\b|\bneural\b|\binference\b", 2),
    ],
    "mobile": [
        (r"\bmobile\s*apps?\b|\bmobile\s*applications?\b|मोबाइल\s*ऐप|మొబైల్\s*యాప్|aplicación\s*móvil|application\s*mobile", 4),
        (r"\bios\b|\bandroid\b|\bapp\s*store\b|\bplay\s*store\b|\bpush\s*notifications?\b", 3),
        (r"\bscreens?\b|\bclass\s*booking\b", 1),
    ],
    "website": [
        (r"\bwebsites?\b|\bweb\s*sites?\b|\blanding\s*pages?\b|वेबसाइट|వెబ్‌సైట్|sitio\s*web|site\s*web", 4),
        (r"\bhome\s*page\b|\bhomepage\b|\bmenu\s*page\b|\babout\s*page\b|\bcontact\s*forms?\b", 2),
        (r"\bresponsive\b|\bmobile\s*compatib\w*\b", 1),
    ],
}


def list_project_templates() -> list[ProjectTemplateInfo]:
    """Return metadata and field schema for all supported project templates."""
    return [
        ProjectTemplateInfo(
            id=cfg["id"],
            label=cfg["label"],
            description=cfg["description"],
            fields=[{"key": k, "label": lbl} for k, lbl in cfg["fields"]],
        )
        for cfg in TEMPLATE_DEFINITIONS.values()
    ]


def suggest_project_template(request_text: str) -> tuple[TemplateCategory, str]:
    """Automatically suggest the closest project category based on request signals."""
    scores: dict[str, int] = {cat: 0 for cat in TEMPLATE_DEFINITIONS}
    matched_terms: dict[str, list[str]] = {cat: [] for cat in TEMPLATE_DEFINITIONS}

    for category, patterns in CATEGORY_SIGNALS.items():
        for pattern, weight in patterns:
            m = re.search(pattern, request_text, flags=re.IGNORECASE)
            if m:
                scores[category] += weight
                matched_terms[category].append(request_text[m.start() : m.end()])

    best_category: TemplateCategory = "website"
    best_score = -1
    for cat in ("ecommerce", "ai_ml", "mobile", "website"):
        if scores[cat] > best_score:
            best_score = scores[cat]
            best_category = cat  # type: ignore[assignment]

    if best_score <= 0:
        return (
            "website",
            "No specialized platform keywords detected; defaulted to Website Development template.",
        )

    evidence_preview = ", ".join(f'"{t}"' for t in matched_terms[best_category][:3])
    label = TEMPLATE_DEFINITIONS[best_category]["label"]
    return (
        best_category,
        f"Suggested {label} based on request wording: {evidence_preview}.",
    )


def _match_quote(text: str, patterns: list[str]) -> str | None:
    for pattern in patterns:
        m = re.search(pattern, text, flags=re.IGNORECASE)
        if m:
            return text[m.start() : m.end()]
    return None


def build_grounded_template_fields(
    category: str,
    request_text: str,
    confirmed: list[ConfirmedRequirement],
    unclear: list[UnclearRequirement],
    explicit_deadline: str | None,
    explicit_budget: str | None,
    open_questions_count: int,
    tbc_label: str = TBC,
) -> list[TemplateFieldResult]:
    """Build deterministic, strictly grounded template fields without inventing details."""
    tpl = TEMPLATE_DEFINITIONS.get(category, TEMPLATE_DEFINITIONS["website"])
    confirmed_summary = ", ".join(f'{c.title} ("{c.original_quote}")' for c in confirmed)
    confirmed_titles = {c.title.lower() for c in confirmed}

    has_ui_unclear = [
        u for u in unclear
        if any(k in u.requirement.lower() for k in ("design", "visual", "usability"))
    ]
    ui_unclear_summary = (
        "; ".join(f'"{u.original_wording}" ({u.requirement})' for u in has_ui_unclear)
        if has_ui_unclear
        else None
    )
    timeline_unclear = [
        u for u in unclear if "timeline" in u.requirement.lower() or "quickly" in u.original_wording.lower()
    ]

    pages_list = [
        f'{c.title} ("{c.original_quote}")'
        for c in confirmed
        if any(k in c.title.lower() for k in ("page", "homepage", "gallery", "blog", "catalog"))
    ]
    features_list = [
        f'{c.title} ("{c.original_quote}")'
        for c in confirmed
        if not any(k in c.title.lower() for k in ("website development", "mobile application", "e-commerce storefront"))
    ]

    platform_quote = _match_quote(request_text, [r"\bios\b(?:\s+and\s+\bandroid\b)?", r"\bandroid\b", r"\bcross[- ]platform\b"])
    responsive_quote = _match_quote(request_text, [r"\bmobile\s+compatib\w*\b", r"\bmobile[- ]friendly\b", r"\bresponsive(?:\s+design)?\b"])
    auth_quote = _match_quote(request_text, [r"\buser\s+login\b", r"\blogin\b", r"\bsign\s*up\b", r"\bauthentication\b", r"\buser\s*accounts?\b"])
    notif_quote = _match_quote(request_text, [r"\bpush\s+notifications?\b", r"\bnotifications?\b", r"\bpush\s*alerts?\b"])
    payment_quote = _match_quote(request_text, [r"\bpayments?\s*integration\b", r"\bpayment\s*gateways?\b", r"\bcheckout\b", r"\bstripe\b", r"\bpaypal\b"])
    admin_quote = _match_quote(request_text, [r"\badmin\s*dashboards?\b", r"\badmin\s*panels?\b", r"\bdashboards?\b"])
    catalog_quote = _match_quote(request_text, [r"\bproduct\s*catalogs?\b", r"\bproducts?\b"])
    cart_quote = _match_quote(request_text, [r"\bshopping\s*carts?\b", r"\bcarts?\b", r"\bcheckout\b"])
    ai_func_quote = _match_quote(request_text, [r"\bmachine\s*learning\b", r"\bdeep\s*learning\b", r"\bclassification\b", r"\bprediction\b", r"\bchatbot\b", r"\bnlp\b", r"\brag\b", r"\bllm\b"])
    dataset_quote = _match_quote(request_text, [r"\bdatasets?\b", r"\btraining\s*data\b", r"\bcsv\b", r"\bimages?\b"])
    metrics_quote = _match_quote(request_text, [r"\baccuracy\b", r"\bf1\b", r"\bprecision\b", r"\brecall\b", r"\blatency\b"])
    api_quote = _match_quote(request_text, [r"\bapi\b", r"\bwebhooks?\b", r"\bintegrations?\b"])

    def field_entry(key: str, label: str) -> TemplateFieldResult:
        # Overview / business / problem fields
        if key in ("project_overview", "application_overview", "business_overview", "problem_statement"):
            if confirmed_summary:
                return TemplateFieldResult(
                    key=key,
                    label=label,
                    value=f"Request covers: {confirmed_summary}.",
                    status="Confirmed",
                )
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "required_pages":
            if pages_list:
                return TemplateFieldResult(key=key, label=label, value=", ".join(pages_list), status="Confirmed")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key in ("core_features", "customer_functionality"):
            if features_list:
                return TemplateFieldResult(key=key, label=label, value="\n".join(f"- {f}" for f in features_list), status="Confirmed")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "deliverables":
            if confirmed:
                return TemplateFieldResult(
                    key=key,
                    label=label,
                    value=", ".join(c.title for c in confirmed),
                    status="Confirmed",
                )
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "timeline":
            if explicit_deadline:
                return TemplateFieldResult(key=key, label=label, value=f'Mentioned in request: "{explicit_deadline}"', status="Confirmed")
            if timeline_unclear:
                w = ", ".join(f'"{u.original_wording}"' for u in timeline_unclear)
                return TemplateFieldResult(key=key, label=label, value=f"Unbounded urgency ({w}); exact date {tbc_label.lower()}", status="Unclear")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "budget":
            if explicit_budget:
                return TemplateFieldResult(key=key, label=label, value=f'Mentioned in request: "{explicit_budget}"', status="Confirmed")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "ui_ux_requirements":
            if ui_unclear_summary:
                return TemplateFieldResult(key=key, label=label, value=f"Unclear direction: {ui_unclear_summary}", status="Unclear")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "responsive_requirements":
            if responsive_quote:
                return TemplateFieldResult(key=key, label=label, value=f'Explicitly requested: "{responsive_quote}"', status="Confirmed")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "target_platform":
            if platform_quote:
                return TemplateFieldResult(key=key, label=label, value=f'Explicitly requested: "{platform_quote}"', status="Confirmed")
            if "mobile application" in confirmed_titles:
                return TemplateFieldResult(key=key, label=label, value="Mobile platform mentioned, iOS/Android choice to be confirmed", status="Unclear")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "authentication":
            if auth_quote:
                return TemplateFieldResult(key=key, label=label, value=f'Explicitly requested: "{auth_quote}"', status="Confirmed")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "notifications":
            if notif_quote:
                return TemplateFieldResult(key=key, label=label, value=f'Explicitly requested: "{notif_quote}"', status="Confirmed")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "payment_integration":
            if payment_quote:
                return TemplateFieldResult(key=key, label=label, value=f'Explicitly requested: "{payment_quote}"', status="Confirmed")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "admin_dashboard":
            if admin_quote:
                return TemplateFieldResult(key=key, label=label, value=f'Explicitly requested: "{admin_quote}"', status="Confirmed")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key in ("product_categories", "product_management"):
            if catalog_quote:
                return TemplateFieldResult(key=key, label=label, value=f'Referenced in request: "{catalog_quote}" (details {tbc_label.lower()})', status="Unclear")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "cart_and_checkout":
            if cart_quote:
                return TemplateFieldResult(key=key, label=label, value=f'Explicitly requested: "{cart_quote}"', status="Confirmed")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "ai_ml_functionality":
            if ai_func_quote:
                return TemplateFieldResult(key=key, label=label, value=f'Explicitly requested: "{ai_func_quote}"', status="Confirmed")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key in ("input_data", "dataset_requirements"):
            if dataset_quote:
                return TemplateFieldResult(key=key, label=label, value=f'Referenced in request: "{dataset_quote}" (format/size {tbc_label.lower()})', status="Unclear")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "evaluation_metrics":
            if metrics_quote:
                return TemplateFieldResult(key=key, label=label, value=f'Referenced in request: "{metrics_quote}"', status="Confirmed")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key in ("integrations", "api_integration_requirements"):
            if api_quote:
                return TemplateFieldResult(key=key, label=label, value=f'Referenced in request: "{api_quote}"', status="Unclear")
            return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

        if key == "open_questions":
            return TemplateFieldResult(
                key=key,
                label=label,
                value=f"{open_questions_count} client clarification questions generated below.",
                status="Unclear" if open_questions_count > 0 else "To be confirmed",
            )

        return TemplateFieldResult(key=key, label=label, value=tbc_label, status="To be confirmed")

    return [field_entry(k, lbl) for k, lbl in tpl["fields"]]
