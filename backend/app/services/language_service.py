"""Language detection, validation, and localization helpers for BriefReady."""

import re
from typing import Literal

SupportedInputLanguage = Literal["auto", "en", "hi", "te", "es", "fr"]
SupportedLanguageCode = Literal["en", "hi", "te", "es", "fr"]

LANGUAGE_NAMES: dict[str, str] = {
    "auto": "Auto-detect",
    "en": "English",
    "hi": "Hindi",
    "te": "Telugu",
    "es": "Spanish",
    "fr": "French",
}

SUPPORTED_INPUT_LANGUAGES = ("auto", "en", "hi", "te", "es", "fr")
SUPPORTED_OUTPUT_LANGUAGES = ("en", "original", "hi", "te", "es", "fr")

DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
TELUGU_RE = re.compile(r"[\u0C00-\u0C7F]")
LATIN_WORD_RE = re.compile(r"\b[a-zA-Z]{3,}\b")

ROMAN_HINDI_MARKERS = re.compile(
    r"\b(?:mujhe|chahiye|banwana|banana|hamare|hamara|ke liye|jaldi|achha|sundar|sampark|seva|dukaan|vyapar)\b",
    flags=re.IGNORECASE,
)
ROMAN_TELUGU_MARKERS = re.compile(
    r"\b(?:naku|kavali|cheyandi|cheyali|oka|mariyu|kosam|twaraga|manchi|andamaina|venuka|samacharam)\b",
    flags=re.IGNORECASE,
)
SPANISH_MARKERS = re.compile(
    r"(?:[áéíóúñ¿¡]|\b(?:necesito|quiero|sitio\s+web|página|páginas|formulario|reservas?|tienda|aplicación|móvil|diseño|rápido|presupuesto|para|con)\b)",
    flags=re.IGNORECASE,
)
FRENCH_MARKERS = re.compile(
    r"(?:[éèêëàâçùûîïô]|\b(?:besoin|veux|site\s+web|page|pages|formulaire|réservation|boutique|application|rapide|moderne|avec|pour|nous|voulons)\b)",
    flags=re.IGNORECASE,
)
ENGLISH_TECH_OR_COMMON_RE = re.compile(
    r"\b(?:website|mobile|app|application|ecommerce|e-commerce|payment|booking|contact|form|login|dashboard|modern|fast|quickly|build|create|need|want|with|and|for|the|project|ai|ml|chatbot|dataset)\b",
    flags=re.IGNORECASE,
)


def detect_language(request_text: str, requested_input: str = "auto") -> dict[str, object]:
    """Detect request language and whether mixed-language wording is present."""
    text = request_text.strip()
    has_devanagari = bool(DEVANAGARI_RE.search(text))
    has_telugu = bool(TELUGU_RE.search(text))
    latin_tokens = LATIN_WORD_RE.findall(text)
    has_english_tokens = bool(ENGLISH_TECH_OR_COMMON_RE.search(text))

    roman_hindi = bool(ROMAN_HINDI_MARKERS.search(text))
    roman_telugu = bool(ROMAN_TELUGU_MARKERS.search(text))
    spanish_hits = len(SPANISH_MARKERS.findall(text))
    french_hits = len(FRENCH_MARKERS.findall(text))

    if has_devanagari:
        detected = "hi"
        method = "script_detection"
        is_mixed = bool(latin_tokens and has_english_tokens)
    elif has_telugu:
        detected = "te"
        method = "script_detection"
        is_mixed = bool(latin_tokens and has_english_tokens)
    elif roman_hindi:
        detected = "hi"
        method = "lexical_detection"
        is_mixed = has_english_tokens
    elif roman_telugu:
        detected = "te"
        method = "lexical_detection"
        is_mixed = has_english_tokens
    elif spanish_hits >= 2 and spanish_hits >= french_hits:
        detected = "es"
        method = "lexical_detection"
        is_mixed = bool(re.search(r"\b(?:need|want|build|quickly|contact form|website)\b", text, re.I))
    elif french_hits >= 2:
        detected = "fr"
        method = "lexical_detection"
        is_mixed = bool(re.search(r"\b(?:need|want|build|quickly|contact form|website)\b", text, re.I))
    else:
        detected = "en"
        method = "default_latin_english"
        is_mixed = False

    if requested_input != "auto":
        effective = requested_input
        if effective != "en" and has_english_tokens:
            is_mixed = True
        method = "user_selected"
    else:
        effective = detected

    return {
        "input_language_requested": requested_input,
        "detected_language": effective,
        "detected_language_name": LANGUAGE_NAMES.get(effective, "English"),
        "is_mixed_language": is_mixed,
        "detection_method": method,
    }


def resolve_output_language(requested_output: str, detected_language: str) -> tuple[str, str]:
    """Resolve 'original' output setting to the concrete language code and display name."""
    if requested_output == "original":
        code = detected_language if detected_language in LANGUAGE_NAMES else "en"
    else:
        code = requested_output
    return code, LANGUAGE_NAMES.get(code, "English")


LOCALIZED_TBC: dict[str, str] = {
    "en": "To be confirmed",
    "hi": "पुष्टि की जानी बाकी है (To be confirmed)",
    "te": "నిర్ధారించాల్సి ఉంది (To be confirmed)",
    "es": "Por confirmar (To be confirmed)",
    "fr": "À confirmer (To be confirmed)",
}

LOCALIZED_TEXT: dict[str, dict[str, str]] = {
    "en": {
        "overview_prefix": "Project request covering: ",
        "scope_prefix": "Explicitly requested scope items: ",
        "scope_suffix": " Exact boundaries and unmentioned details remain to be confirmed.",
        "deliverables_suffix": " (exact deliverable format to be confirmed)",
        "mentioned_prefix": "Mentioned in request: ",
        "confirmed_indicator": "Exact phrase matched in request",
        "q_deadline": "What is your target launch date or exact deadline?",
        "q_scope": "Are there any additional pages or features needed beyond those mentioned in your request?",
        "q_contact": "What specific fields should the contact form include, and where should submissions be delivered?",
        "q_booking": "How should booking availability, time slots, and confirmation notifications work?",
        "q_content": "Who will provide the written content, imagery, and any existing branding assets?",
        "q_design": "Could you share 2-3 reference examples that reflect the look and feel you expect?",
        "q_acceptance": "What are your acceptance criteria for considering the project complete?",
        "chk_scope": "Confirm complete scope and final page/feature list",
        "chk_timeline": "Agree on target launch date and budget constraints",
        "chk_content": "Confirm content ownership and collect visual references",
        "chk_contact": "Define contact form fields and submission routing",
        "chk_booking": "Confirm booking rules, availability slots, and notifications",
        "chk_acceptance": "Document measurable acceptance criteria before build begins",
        "miss_pages": "Number of pages",
        "miss_pages_why": "Total page count and complete site structure determine design, content, and build scope.",
        "miss_pages_q": "Which complete set of pages is required beyond what was mentioned?",
        "miss_deadline": "Exact deadline",
        "miss_deadline_why": "A concrete target date is required to plan milestones and confirm feasibility.",
        "miss_deadline_q": "What is your target launch date or hard deadline?",
        "miss_budget": "Budget and constraints",
        "miss_budget_why": "Budget and operational constraints determine feasible scope and third-party service options.",
        "miss_budget_q": "Do you have a target budget range or specific technical constraints?",
        "miss_content": "Content provider",
        "miss_content_why": "Knowing who supplies copy, images, and branding prevents project bottlenecks.",
        "miss_content_q": "Will you provide all text, logos, and images, or is content creation needed?",
        "miss_design": "Design references and UX expectations",
        "miss_design_why": "Reference examples and UX expectations align visual style, layout structure, and user interaction flows before design work begins.",
        "miss_design_q": "Can you share 2-3 reference websites or products you like, along with any layout, navigation, or user experience expectations?",
        "miss_contact": "Contact form fields",
        "miss_contact_why": "Form inputs, validation, spam protection, and submission destination define implementation scope.",
        "miss_contact_q": "What fields should the contact form collect, and where should submissions be sent?",
        "miss_booking": "Booking workflow and rules",
        "miss_booking_why": "Booking rules such as time slots, capacity limits, confirmations, and cancellations shape system logic.",
        "miss_booking_q": "How should booking availability, party sizes, and confirmation notifications work?",
        "miss_acceptance": "Acceptance criteria",
        "miss_acceptance_why": "Clear completion criteria prevent scope ambiguity at final handoff.",
        "miss_acceptance_q": "What must be verified for you to consider the project complete?",
    },
    "hi": {
        "overview_prefix": "अनुरोध में शामिल मुख्य आवश्यकताएँ: ",
        "scope_prefix": "अनुरोध में स्पष्ट रूप से उल्लिखित कार्यक्षेत्र: ",
        "scope_suffix": " शेष सीमाएँ और विवरण पुष्टि के लिए लंबित हैं।",
        "deliverables_suffix": " (अंतिम डिलीवरेबल प्रारूप की पुष्टि बाकी है)",
        "mentioned_prefix": "अनुरोध में उल्लिखित: ",
        "confirmed_indicator": "मूल अनुरोध से सटीक उद्धरण सत्यापित",
        "q_deadline": "आपकी लक्षित लॉन्च तिथि या अंतिम समय-सीमा (deadline) क्या है?",
        "q_scope": "अनुरोध में बताए गए फीचर्स के अलावा क्या कोई अतिरिक्त पेज या सुविधाएँ आवश्यक हैं?",
        "q_contact": "संपर्क फ़ॉर्म (contact form) में कौन-कौन से फ़ील्ड होने चाहिए और संदेश किस ईमेल पर भेजे जाएँ?",
        "q_booking": "बुकिंग स्लॉट, उपलब्धता नियम और कन्फ़र्मेशन नोटिफिकेशन कैसे काम करने चाहिए?",
        "q_content": "वेबसाइट/ऐप का टेक्स्ट, चित्र और ब्रांडिंग सामग्री कौन उपलब्ध कराएगा?",
        "q_design": "क्या आप 2-3 संदर्भ उदाहरण (reference links) साझा कर सकते हैं जो आपकी अपेक्षित डिज़ाइन शैली दिखाते हों?",
        "q_acceptance": "प्रोजेक्ट को पूर्ण मानने के लिए आपकी स्वीकृति कसौटी (acceptance criteria) क्या होगी?",
        "chk_scope": "पूर्ण कार्यक्षेत्र और अंतिम पेज/फीचर सूची की पुष्टि करें",
        "chk_timeline": "लक्षित लॉन्च तिथि और बजट सीमाओं पर सहमति बनाएं",
        "chk_content": "सामग्री स्वामित्व की पुष्टि करें और डिज़ाइन संदर्भ एकत्र करें",
        "chk_contact": "संपर्क फ़ॉर्म फ़ील्ड और सबमिशन रूटिंग परिभाषित करें",
        "chk_booking": "बुकिंग नियम, टाइम स्लॉट और नोटिफिकेशन की पुष्टि करें",
        "chk_acceptance": "निर्माण शुरू होने से पहले स्पष्ट स्वीकृति मानदंड लिखें",
        "miss_pages": "पेजों की संख्या (Number of pages)",
        "miss_pages_why": "कुल पेज और साइट संरचना से डिज़ाइन, सामग्री और विकास कार्य तय होता है।",
        "miss_pages_q": "उल्लिखित पेजों के अलावा और कौन-कौन से पेज आवश्यक हैं?",
        "miss_deadline": "सटीक समय-सीमा (Exact deadline)",
        "miss_deadline_why": "माइलस्टोन और कार्यक्षमता की योजना बनाने के लिए स्पष्ट तिथि आवश्यक है।",
        "miss_deadline_q": "आपकी लक्षित लॉन्च तिथि या अंतिम समय-सीमा क्या है?",
        "miss_budget": "बजट और सीमाएँ (Budget and constraints)",
        "miss_budget_why": "बजट और तकनीकी सीमाएँ प्रोजेक्ट की तकनीक और कार्यक्षेत्र तय करती हैं।",
        "miss_budget_q": "क्या आपके पास कोई निर्धारित बजट सीमा या तकनीकी प्रतिबंध है?",
        "miss_content": "सामग्री प्रदाता (Content provider)",
        "miss_content_why": "टेक्स्ट, लोगो और चित्र कौन देगा यह तय न होने से प्रोजेक्ट में देरी होती है।",
        "miss_content_q": "क्या आप सभी टेक्स्ट, लोगो और चित्र प्रदान करेंगे, या सामग्री निर्माण की आवश्यकता है?",
        "miss_design": "डिज़ाइन संदर्भ और UX अपेक्षाएँ (Design references and UX expectations)",
        "miss_design_why": "संदर्भ उदाहरण और UX अपेक्षाएँ डिज़ाइन शुरू होने से पहले शैली और नेविगेशन स्पष्ट करती हैं।",
        "miss_design_q": "क्या आप 2-3 पसंद आने वाली वेबसाइट/ऐप के उदाहरण और UX अपेक्षाएँ साझा कर सकते हैं?",
        "miss_contact": "संपर्क फ़ॉर्म फ़ील्ड (Contact form fields)",
        "miss_contact_why": "फ़ॉर्म इनपुट, सत्यापन और ईमेल रूटिंग से बैकएंड कार्य तय होता है।",
        "miss_contact_q": "संपर्क फ़ॉर्म में कौन से फ़ील्ड चाहिए और सबमिशन कहाँ भेजे जाएँ?",
        "miss_booking": "बुकिंग नियम और कार्यप्रवाह (Booking workflow)",
        "miss_booking_why": "टाइम स्लॉट, क्षमता सीमा और कन्फ़र्मेशन सिस्टम लॉजिक को निर्धारित करते हैं।",
        "miss_booking_q": "बुकिंग उपलब्धता, स्लॉट और कन्फ़र्मेशन संदेश कैसे काम करने चाहिए?",
        "miss_acceptance": "स्वीकृति मानदंड (Acceptance criteria)",
        "miss_acceptance_why": "स्पष्ट पूर्णता मानदंड अंतिम डिलीवरी के समय भ्रम से बचाते हैं।",
        "miss_acceptance_q": "प्रोजेक्ट को पूर्ण मानने के लिए किन चीज़ों का सत्यापन होना आवश्यक है?",
    },
    "te": {
        "overview_prefix": "అభ్యర్థనలో ఉన్న ప్రధాన అంశాలు: ",
        "scope_prefix": "అభ్యర్థనలో స్పష్టంగా పేర్కొన్న పరిధి: ",
        "scope_suffix": " మిగిలిన వివరాలు మరియు సరిహద్దులు నిర్ధారించాల్సి ఉంది.",
        "deliverables_suffix": " (తుది డెలివరబుల్ ఫార్మాట్ నిర్ధారించాల్సి ఉంది)",
        "mentioned_prefix": "అభ్యర్థనలో పేర్కొనబడింది: ",
        "confirmed_indicator": "మూల అభ్యర్థన నుండి ఖచ్చితమైన వాక్యం ధృవీకరించబడింది",
        "q_deadline": "మీ లక్ష్య ప్రారంభ తేదీ లేదా తుది గడువు (deadline) ఏమిటి?",
        "q_scope": "మీరు పేర్కొన్న వాటికి మించి అదనపు పేజీలు లేదా ఫీచర్లు అవసరమా?",
        "q_contact": "కాంటాక్ట్ ఫారమ్‌లో ఏ ఫీల్డ్స్ ఉండాలి మరియు వివరాలను ఏ ఇమెయిల్‌కు పంపాలి?",
        "q_booking": "బుకింగ్ సమయాలు, అందుబాటు నియమాలు మరియు నిర్ధారణ నోటిఫికేషన్లు ఎలా పనిచేయాలి?",
        "q_content": "టెక్స్ట్ కంటెంట్, చిత్రాలు మరియు బ్రాండింగ్ ఆస్తులను ఎవరు అందిస్తారు?",
        "q_design": "మీరు ఆశించే డిజైన్ శైలిని చూపించే 2-3 రిఫరెన్స్ వెబ్‌సైట్‌లు లేదా యాప్‌లను పంచుకోగలరా?",
        "q_acceptance": "ప్రాజెక్ట్ పూర్తయిందని పరిగణించడానికి మీ ఆమోద ప్రమాణాలు (acceptance criteria) ఏమిటి?",
        "chk_scope": "పూర్తి పరిధి మరియు పేజీ/ఫీచర్ జాబితాను నిర్ధారించండి",
        "chk_timeline": "లక్ష్య ప్రారంభ తేదీ మరియు బడ్జెట్ పరిమితులపై ఒప్పందం చేసుకోండి",
        "chk_content": "కంటెంట్ యాజమాన్యాన్ని నిర్ధారించి డిజైన్ రిఫరెన్స్‌లను సేకరించండి",
        "chk_contact": "కాంటాక్ట్ ఫారమ్ ఫీల్డ్స్ మరియు పంపే విధానాన్ని నిర్ణయించండి",
        "chk_booking": "బుకింగ్ నియమాలు, సమయ స్లాట్లు మరియు నోటిఫికేషన్లను నిర్ధారించండి",
        "chk_acceptance": "నిర్మాణం ప్రారంభమయ్యే ముందు ఆమోద ప్రమాణాలను నమోదు చేయండి",
        "miss_pages": "పేజీల సంఖ్య (Number of pages)",
        "miss_pages_why": "మొత్తం పేజీల సంఖ్య డిజైన్, కంటెంట్ మరియు డెవలప్‌మెంట్ పనిని నిర్ణయిస్తుంది.",
        "miss_pages_q": "పేర్కొన్న పేజీలతో పాటు ఇంకా ఏయే పేజీలు అవసరం?",
        "miss_deadline": "ఖచ్చితమైన గడువు (Exact deadline)",
        "miss_deadline_why": "మైలురాళ్లను ప్రణాళిక చేయడానికి ఖచ్చితమైన తేదీ అవసరం.",
        "miss_deadline_q": "మీ లక్ష్య ప్రారంభ తేదీ లేదా తుది గడువు ఏమిటి?",
        "miss_budget": "బడ్జెట్ మరియు పరిమితులు (Budget and constraints)",
        "miss_budget_why": "బడ్జెట్ మరియు సాంకేతిక పరిమితులు సాధ్యమైన పరిధిని నిర్ణయిస్తాయి.",
        "miss_budget_q": "మీకు నిర్ణీత బడ్జెట్ పరిధి లేదా ప్రత్యేక సాంకేతిక పరిమితులు ఉన్నాయా?",
        "miss_content": "కంటెంట్ ప్రొవైడర్ (Content provider)",
        "miss_content_why": "టెక్స్ట్, లోగోలు మరియు చిత్రాలు ఎవరు ఇస్తారో తెలియకపోతే ఆలస్యం జరుగుతుంది.",
        "miss_content_q": "టెక్స్ట్, లోగోలు మరియు చిత్రాలను మీరే అందిస్తారా లేదా కంటెంట్ రూపొందించాలా?",
        "miss_design": "డిజైన్ రిఫరెన్స్‌లు మరియు UX అంచనాలు",
        "miss_design_why": "రిఫరెన్స్ ఉదాహరణలు డిజైన్ పనికి ముందే దృశ్య శైలి మరియు నావిగేషన్‌ను స్పష్టం చేస్తాయి.",
        "miss_design_q": "మీకు నచ్చిన 2-3 రిఫరెన్స్ సైట్లు మరియు UX అంచనాలను పంచుకోగలరా?",
        "miss_contact": "కాంటాక్ట్ ఫారమ్ ఫీల్డ్స్",
        "miss_contact_why": "ఫారమ్ ఇన్‌పుట్‌లు మరియు ఇమెయిల్ రూటింగ్ అమలు పరిధిని నిర్ణయిస్తాయి.",
        "miss_contact_q": "కాంటాక్ట్ ఫారమ్‌లో ఏ ఫీల్డ్స్ కావాలి మరియు ఎక్కడికి పంపాలి?",
        "miss_booking": "బుకింగ్ నియమాలు మరియు విధానం",
        "miss_booking_why": "సమయ స్లాట్లు, పరిమితులు మరియు నిర్ధారణలు సిస్టమ్ లాజిక్‌ను రూపొందిస్తాయి.",
        "miss_booking_q": "బుకింగ్ అందుబాటు, స్లాట్లు మరియు నిర్ధారణ సందేశాలు ఎలా పనిచేయాలి?",
        "miss_acceptance": "ఆమోద ప్రమాణాలు (Acceptance criteria)",
        "miss_acceptance_why": "స్పష్టమైన పూర్తి ప్రమాణాలు తుది డెలివరీలో అస్పష్టతను నివారిస్తాయి.",
        "miss_acceptance_q": "ప్రాజెక్ట్ పూర్తయిందని నిర్ధారించడానికి ఏమి తనిఖీ చేయాలి?",
    },
    "es": {
        "overview_prefix": "Solicitud de proyecto que abarca: ",
        "scope_prefix": "Elementos de alcance solicitados explícitamente: ",
        "scope_suffix": " Los límites exactos y detalles omitidos quedan por confirmar.",
        "deliverables_suffix": " (formato exacto de entregables por confirmar)",
        "mentioned_prefix": "Mencionado en la solicitud: ",
        "confirmed_indicator": "Frase exacta verificada en la solicitud",
        "q_deadline": "¿Cuál es la fecha objetivo de lanzamiento o plazo límite exacto?",
        "q_scope": "¿Se necesitan páginas o funcionalidades adicionales más allá de lo mencionado en su solicitud?",
        "q_contact": "¿Qué campos específicos debe incluir el formulario de contacto y a qué correo deben enviarse?",
        "q_booking": "¿Cómo deben funcionar los horarios disponibles, límites de capacidad y confirmaciones de reserva?",
        "q_content": "¿Quién proporcionará los textos, imágenes y recursos de marca existentes?",
        "q_design": "¿Podría compartir 2 o 3 sitios o aplicaciones de referencia que reflejen el estilo esperado?",
        "q_acceptance": "¿Cuáles son sus criterios de aceptación para considerar el proyecto terminado?",
        "chk_scope": "Confirmar el alcance completo y la lista final de páginas/funciones",
        "chk_timeline": "Acordar la fecha límite de lanzamiento y restricciones de presupuesto",
        "chk_content": "Confirmar responsable de contenido y recopilar referencias visuales",
        "chk_contact": "Definir los campos del formulario de contacto y destino de envío",
        "chk_booking": "Confirmar reglas de reserva, franjas horarias y notificaciones",
        "chk_acceptance": "Documentar criterios de aceptación medibles antes de iniciar el desarrollo",
        "miss_pages": "Número de páginas",
        "miss_pages_why": "La cantidad total de páginas determina el esfuerzo de diseño, contenido y desarrollo.",
        "miss_pages_q": "¿Qué conjunto completo de páginas se requiere además de lo mencionado?",
        "miss_deadline": "Fecha límite exacta",
        "miss_deadline_why": "Se requiere una fecha concreta para planificar hitos y viabilidad.",
        "miss_deadline_q": "¿Cuál es su fecha objetivo de lanzamiento o plazo límite?",
        "miss_budget": "Presupuesto y restricciones",
        "miss_budget_why": "El presupuesto y restricciones técnicas definen el alcance viable.",
        "miss_budget_q": "¿Tiene un rango de presupuesto o restricciones técnicas específicas?",
        "miss_content": "Proveedor de contenido",
        "miss_content_why": "Saber quién aporta textos, logotipos e imágenes evita cuellos de botella.",
        "miss_content_q": "¿Proporcionará todos los textos, logotipos e imágenes o necesita creación de contenido?",
        "miss_design": "Referencias de diseño y expectativas de UX",
        "miss_design_why": "Los ejemplos de referencia alinean el estilo visual y flujo de navegación antes de diseñar.",
        "miss_design_q": "¿Puede compartir 2 o 3 ejemplos de referencia y sus expectativas de experiencia de usuario?",
        "miss_contact": "Campos del formulario de contacto",
        "miss_contact_why": "Los campos, validaciones y destino de envío definen el alcance técnico.",
        "miss_contact_q": "¿Qué campos debe recopilar el formulario y adónde deben enviarse?",
        "miss_booking": "Flujo y reglas de reserva",
        "miss_booking_why": "Las franjas horarias, capacidad y confirmaciones definen la lógica del sistema.",
        "miss_booking_q": "¿Cómo deben gestionarse la disponibilidad, reservas y confirmaciones?",
        "miss_acceptance": "Criterios de aceptación",
        "miss_acceptance_why": "Criterios claros evitan ambigüedades en la entrega final.",
        "miss_acceptance_q": "¿Qué debe verificarse para considerar el proyecto finalizado?",
    },
    "fr": {
        "overview_prefix": "Demande de projet couvrant : ",
        "scope_prefix": "Éléments de périmètre demandés explicitement : ",
        "scope_suffix": " Les limites exactes et détails non mentionnés restent à confirmer.",
        "deliverables_suffix": " (format exact des livrables à confirmer)",
        "mentioned_prefix": "Mentionné dans la demande : ",
        "confirmed_indicator": "Expression exacte vérifiée dans la demande",
        "q_deadline": "Quelle est votre date de lancement cible ou échéance exacte ?",
        "q_scope": "D'autres pages ou fonctionnalités sont-elles nécessaires au-delà de celles mentionnées ?",
        "q_contact": "Quels champs précis le formulaire de contact doit-il contenir et où envoyer les messages ?",
        "q_booking": "Comment la disponibilité des créneaux, les limites et les confirmations doivent-elles fonctionner ?",
        "q_content": "Qui fournira les textes, images et éléments de marque existants ?",
        "q_design": "Pouvez-vous partager 2 ou 3 exemples de référence reflétant le style souhaité ?",
        "q_acceptance": "Quels sont vos critères d'acceptation pour considérer le projet terminé ?",
        "chk_scope": "Confirmer le périmètre complet et la liste finale des pages/fonctionnalités",
        "chk_timeline": "Valider la date cible de lancement et les contraintes budgétaires",
        "chk_content": "Confirmer le fournisseur de contenu et recueillir des références visuelles",
        "chk_contact": "Définir les champs du formulaire de contact et le routage des soumissions",
        "chk_booking": "Confirmer les règles de réservation, créneaux et notifications",
        "chk_acceptance": "Documenter des critères d'acceptation mesurables avant le développement",
        "miss_pages": "Nombre de pages",
        "miss_pages_why": "Le nombre total de pages détermine la charge de design, contenu et développement.",
        "miss_pages_q": "Quelle est la liste complète des pages nécessaires ?",
        "miss_deadline": "Échéance exacte",
        "miss_deadline_why": "Une date concrète est indispensable pour planifier les jalons.",
        "miss_deadline_q": "Quelle est votre date de lancement cible ou date limite ?",
        "miss_budget": "Budget et contraintes",
        "miss_budget_why": "Le budget et les contraintes techniques déterminent le périmètre réalisable.",
        "miss_budget_q": "Avez-vous une fourchette budgétaire ou des contraintes techniques particulières ?",
        "miss_content": "Fournisseur de contenu",
        "miss_content_why": "Identifier qui fournit textes, logos et visuels évite les blocages.",
        "miss_content_q": "Fournirez-vous les textes, logos et images ou faut-il créer le contenu ?",
        "miss_design": "Références de design et attentes UX",
        "miss_design_why": "Les références alignent l'esthétique et les parcours utilisateurs avant la conception.",
        "miss_design_q": "Pouvez-vous partager 2 ou 3 sites de référence et vos attentes UX ?",
        "miss_contact": "Champs du formulaire de contact",
        "miss_contact_why": "Les champs et le routage définissent le périmètre technique.",
        "miss_contact_q": "Quels champs le formulaire doit-il collecter et où envoyer les réponses ?",
        "miss_booking": "Règles et parcours de réservation",
        "miss_booking_why": "Les créneaux, capacités et confirmations structurent la logique applicative.",
        "miss_booking_q": "Comment doivent fonctionner les disponibilités et confirmations de réservation ?",
        "miss_acceptance": "Critères d'acceptation",
        "miss_acceptance_why": "Des critères clairs évitent toute ambiguïté lors de la livraison finale.",
        "miss_acceptance_q": "Que faut-il vérifier pour valider l'achèvement du projet ?",
    },
}


def get_tbc(lang: str) -> str:
    return LOCALIZED_TBC.get(lang, LOCALIZED_TBC["en"])


def get_text(lang: str, key: str) -> str:
    table = LOCALIZED_TEXT.get(lang, LOCALIZED_TEXT["en"])
    return table.get(key, LOCALIZED_TEXT["en"].get(key, ""))
