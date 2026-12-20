# BriefReady

**Turn unclear client requests into clear, structured project briefs.**

![React](https://img.shields.io/badge/React-19-61DAFB?style=flat-square&logo=react&logoColor=000)
![Vite](https://img.shields.io/badge/Vite-6-646CFF?style=flat-square&logo=vite&logoColor=fff)
![FastAPI](https://img.shields.io/badge/FastAPI-Python-009688?style=flat-square&logo=fastapi&logoColor=fff)
![Gemini](https://img.shields.io/badge/AI-Google%20Gemini%20SDK-4285F4?style=flat-square&logo=google&logoColor=fff)

---

## Project Overview

**BriefReady** is a full-stack AI-powered requirement clarification and scope-analysis web application. It transforms vague, unstructured client messages into structured, editable project briefs backed strictly by evidence from the original request.

Rather than letting assumptions turn into deliverables, BriefReady separates every client request into:

- **Confirmed Requirements** — concrete deliverables explicitly stated in the request, linked to exact verbatim quotations (`original_quote` and `evidence_quotes`).
- **Unclear Requirements** — ambiguous, subjective, or unbounded wording (`original_wording`) that requires clarification before estimating or building.
- **Missing Information** — omitted project decisions (deadlines, budgets, page counts, content ownership, acceptance criteria) paired with targeted client clarification questions.

From this analysis, BriefReady generates an editable project brief tailored to the project category, an interactive deliverables checklist, prioritized client follow-up questions, and an evidence-grounded scope-change comparison workflow when client requirements evolve.

---

## Live Demo and Important Links

| Resource | Link |
| :--- | :--- |
| **Live Application** | https://brief-ready-coral-one.vercel.app |
| **Backend API** | https://briefready-api-q81q.onrender.com |
| **API Health Check** | https://briefready-api-q81q.onrender.com/api/health |
| **Interactive API Docs** | https://briefready-api-q81q.onrender.com/docs |
| **GitHub Repository** | https://github.com/MohammadNajreAlam786/BriefReady |

> **Note:** On Render's free tier, the backend API may take a short cold-start delay on the first request after periods of inactivity. **Mock Analysis** works immediately once the API wakes, while **Google Gemini** availability depends on configured server credentials and API quotas.

---

## Problem Statement

> *"Client requests often leave important scope decisions unanswered."*

Freelancers, software engineers, designers, and small product teams regularly receive unstructured project inquiries over email or chat, such as:

*"Build a modern website quickly with an attractive design and contact form."*

While the high-level goal is recognizable, essential engineering and delivery questions remain unanswered: number of pages, exact deadline, budget constraints, content provider, design references, form fields, and completion criteria. Guessing answers to fill these gaps creates avoidable problems:

- **Scope ambiguity** between client expectations and developer assumptions.
- **Inaccurate estimates** driven by unclarified complexity.
- **Repeated clarification loops** instead of structured follow-ups.
- **Mid-project rework** and **delivery delays** caused by late scope discoveries.

BriefReady makes what is explicitly confirmed, what is ambiguous, and what is missing visible before development begins—while keeping humans in control of every edit before communicating with a client.

---

## Key Features

### Core Requirement Analysis
- **Client Request Editor:** Multi-line request input (`5`–`5,000` characters) with live character count, length validation, clear action, and three built-in sample requests (Website, Mobile App, E-Commerce).
- **Selectable Providers:** Choose between deterministic **Mock Analysis** (default for new sessions) and live **Google Gemini** AI per request.
- **Evidence-Backed Classification:**
  - **Confirmed Requirements** with exact verbatim quotation (`original_quote`), multi-statement evidence (`evidence_quotes`), and explanation.
  - **Unclear Requirements** preserving ambiguous source phrasing (`original_wording`) and explaining why clarification is required.
  - **Missing Information** highlighting omitted decisions, impact rationale, and suggested follow-up prompts.

### Project Brief, Checklist & Questions
- **Project-Specific Templates:** Automatically suggests or manually applies specialized brief structures for **Website Development**, **Mobile Application**, **E-commerce Platform**, and **AI/ML Project** (in addition to a nine-section baseline `project_brief`).
- **Editable Fields & Unresolved Markers:** Edit any brief field inline; unsupported or unmentioned fields remain marked `To be confirmed`.
- **Interactive Deliverables Checklist:** Check off, add, edit, and delete readiness items with a live completion progress bar.
- **Prioritized Clarification Questions:** Edit question text, switch priority (**High**, **Medium**, **Low**), and copy individual questions or the entire list.
- **Live Copy & Export Actions:** Copy the complete formatted brief, checklist, or client questions directly from the latest edited state.

### Scope Change Detection & Multilingual Workspace
- **Smart Scope-Change Detection:** Compare an original client request (or load the active analysis request) against an updated request to identify **Added**, **Modified**, **Removed**, and **Uncertain** requirements with exact evidence quotes, priority tags, overall scope impact (`None`–`High`), session history, and a copyable report.
- **Multilingual Support:** Accepts requests in English, Hindi, Telugu, Spanish, French, and mixed-language text with automatic language detection and configurable output language while keeping source quotes verbatim.
- **Browser Persistence & Diagnostics:** Saves drafts, language/template preferences, and scope comparison history in `localStorage`, keeps session provider choice in `sessionStorage`, and displays an independent backend connectivity indicator (`API Connected` / `API Offline`).

---

## How BriefReady Works

### A. Requirement Clarification Workflow
1. Paste a raw client message (or select one of the example requests).
2. Select **Request Language**, **Brief Output Language**, **Project Brief Template** (`auto` or explicit category), and **Analysis Provider** (**Mock Analysis** or **Google Gemini**).
3. Submit **Analyze Request** (`POST /api/analyze`).
4. Review **Confirmed Requirements** (verifying quoted evidence), **Unclear Requirements**, and **Missing Information**.
5. Switch or customize the generated **Project Brief** template and edit fields directly.
6. Manage the **Deliverables Checklist** and refine **Client Clarification Questions**.
7. Copy the updated brief, checklist, or questions to send back to the client.

### B. Scope Change Comparison Workflow
1. Switch to the **Scope Detection** tab in the workspace navigation.
2. Enter the **Original Client Request** (or click **Load Current Analysis Request**) and paste the **Updated Client Request**.
3. Run **Detect Scope Changes** (`POST /api/scope/compare`) to review side-by-side diffs, exact supporting quotes, overall scope impact, and session comparison history.

---

## System Architecture

BriefReady decouples its React SPA from a FastAPI analysis orchestration service, unified internal Pydantic drafts, provider adapters, and an independent grounding validation pipeline:

```mermaid
flowchart TD
    User["User Browser (React 19 + Vite + Tailwind CSS 4)"] -->|"POST /api/analyze"| AnalyzeAPI["FastAPI Backend (routes.py)"]
    User -->|"POST /api/scope/compare"| ScopeAPI["FastAPI Backend (routes.py)"]
    User -->|"GET /api/templates"| TemplatesAPI["Template Registry (template_registry.py)"]

    AnalyzeAPI --> Service["AnalysisService & Traffic Guard"]
    ScopeAPI --> Service

    Service --> Factory["ProviderFactory (Per-Request Selection)"]
    Factory -->|"provider = mock (default)"| Mock["MockAnalysisProvider & Scope Engine"]
    Factory -->|"provider = gemini"| Gemini["GeminiAnalysisProvider (google-genai SDK)"]

    Mock --> Draft["Shared AnalysisDraft / ScopeCompareDraft"]
    Gemini --> Draft

    Draft --> Validator["Shared Grounding Validator (grounding_validator.py / scope_service.py)"]
    Validator -->|"Validates exact quotes & sanitizes fields"| Response["AnalyzeResponse / ScopeCompareResponse"]
    Validator -->|"Live Gemini quote failure (max 1 retry)"| Gemini
    Response --> Storage["BriefReady Workspace + LocalStorage Drafts"]
```

---

## Technology Stack

| Layer | Technologies Used |
| :--- | :--- |
| **Frontend** | React (`^19.0.0`), Vite (`^6.1.0`), JavaScript (ES Modules), Tailwind CSS (`^4.0.0`, `@tailwindcss/vite`), Lucide React (`^0.475.0`) |
| **Backend** | Python, FastAPI (`>=0.115.0`), Uvicorn (`>=0.32.0`), Pydantic (`>=2.10.0`), `python-dotenv` (`>=1.0.1`), HTTPX (`>=0.28.0`) |
| **AI & Analysis** | Google Gemini API via official `google-genai` SDK (`==3.9.0`), Deterministic Mock Analysis Engine |
| **Testing** | Pytest (`>=8.3.0`), Node.js Built-in Test Runner (`node --test`) |
| **Deployment** | Vercel (Frontend), Render (Backend), GitHub |

---

## AI Provider Integration

BriefReady routes every request explicitly through `ProviderFactory` (`backend/app/services/providers/provider_factory.py`) supporting two adapters sharing `BaseAnalysisProvider`:

| Provider | Selection | Execution Behavior | Use Case |
| :--- | :--- | :--- | :--- |
| **`mock`** | Default for new sessions and omitted API `provider` fields | Deterministic rule-based analysis and scope comparison; zero external API calls | Instant demos, offline/local testing, quota-free fallback check |
| **`gemini`** | User-selected per request in the UI or API payload | Async structured JSON/Pydantic generation via Google's `google-genai` SDK (`gemini-3.1-flash-lite` by default) protected by `GeminiTrafficGuard` | Live AI analysis across complex, multi-paragraph, or multilingual requests |

### Operational Safeguards
- **No Silent Mock Fallback:** If Google Gemini fails (quota exhaustion `429`, missing key `503`, timeout, network failure, safety block, or validation rejection `502`), BriefReady surfaces a clear error message, keeps the user's input intact, and **never** disguises Mock output as live AI analysis.
- **Public Traffic Protection:** `GeminiTrafficGuard` (`backend/app/services/rate_limiter.py`) enforces bounded concurrency (`GEMINI_MAX_CONCURRENT_REQUESTS`) and sliding-window rate limits (`GEMINI_RATE_LIMIT_REQUESTS` / `GEMINI_RATE_LIMIT_WINDOW_SECONDS`) on Gemini requests while leaving Mock unthrottled.

---

## Evidence Grounding and Validation

In requirement engineering tools, AI-hallucinated assumptions become scope disputes if presented as agreed deliverables. BriefReady enforces a mandatory backend validation stage (`backend/app/services/grounding_validator.py` and `backend/app/services/scope_service.py`) after both Mock and Gemini adapters return drafts:

### Grounding Guarantees
- **Exact Contiguous Substring Verification:** Every Confirmed requirement (`original_quote`) and Unclear requirement (`original_wording`) must match an exact contiguous substring of the original client request.
- **Multi-Statement Evidence (`evidence_quotes`):** When a confirmed requirement combines facts from separate sentences (for example, desktop storefront and native mobile apps), `ConfirmedRequirementDraft` and `ConfirmedRequirement` support multiple independent contiguous substrings via `evidence_quotes` rather than merging sentences with `...`.
- **Safe Whitespace & Delimiter Normalization:** `_extract_exact_contiguous_quote` safely unwraps stray outer quote marks (`"..."`, `'...'`, `“...”`, `` `...` ``) or single leading bullet markers (`- `, `* `, `• `) and aligns `\r\n` / whitespace formatting only if the resulting slice is returned verbatim from `original_request`.
- **Strict Rejection of Paraphrases, Translations & Subjective Claims:** Non-contiguous stitches containing `...`/`…`, translated quotes, missing/invented phrases, or vague adjectives (`modern`, `quickly`, `attractive`, etc.) trigger `EvidenceValidationError`. Ambiguous or omitted details must be categorized under Unclear or Missing instead of Confirmed.
- **Unsupported Field Sanitization:** Unsubstantiated project brief or template fields (invented frameworks, timelines, budgets, or objectives absent from the client request) are forced back to `To be confirmed`.
- **Bounded Corrective Retry for Gemini:** If a live Gemini response fails evidence validation on attempt 1, `AnalysisService` sends **one bounded corrective retry** (`build_grounding_retry_feedback`) instructing Gemini to copy exact contiguous substrings from `<client_request>` or split multi-statement evidence into `evidence_quotes`. If the retry still fails grounding validation, `AnalysisService` fails closed and returns HTTP `502 Bad Gateway` without bypassing the validator.

---

## Supported Languages

`backend/app/services/language_service.py` provides script and lexical language detection alongside localized analysis output:

| Code | Language | Support Details |
| :--- | :--- | :--- |
| `auto` | Auto-detect | Detects script and lexical markers automatically (default input setting) |
| `en` | English | Full analysis, templates, and scope comparison |
| `hi` | Hindi | Devanagari script and common Romanized Hindi markers |
| `te` | Telugu | Telugu script and common Romanized Telugu markers |
| `es` | Spanish | Spanish accents and lexical markers |
| `fr` | French | French accents and lexical markers |

- **Mixed-Language Requests:** Requests combining multiple languages (e.g., Hindi/Telugu prompts with English feature names like `restaurant website` or `online booking`) are flagged with `is_mixed_language: true`.
- **Output Language Control:** Users can output the generated brief and questions in **English** (`output_language: "en"`) or **Match Request Language** (`output_language: "original"`).
- **Verbatim Quote Integrity:** Regardless of output language, `original_quote`, `evidence_quotes`, and `original_wording` preserve the client's original text verbatim without translation.

---

## Project-Specific Templates

`backend/app/services/template_registry.py` exposes four specialized brief templates (`GET /api/templates`) alongside `auto` suggestion (`suggest_project_template`), with manual override support before or after analysis without losing the request text:

| Category (`project_type`) | Fields | Key Template Fields Covered |
| :--- | :---: | :--- |
| **Website Development** (`website`) | 13 | Project overview, Website purpose, Target audience, Required pages, Core features, UI/UX requirements, Responsive requirements, Integrations, Technical requirements, Deliverables, Timeline, Budget, Open questions |
| **Mobile Application** (`mobile`) | 14 | Application overview, Target platform (`Android/iOS/Both`), Target audience, User roles, Core features, Screens and navigation, Authentication, Notifications, Integrations, Technical requirements, Deliverables, Timeline, Budget, Open questions |
| **E-commerce Platform** (`ecommerce`) | 15 | Business overview, Product categories, Customer functionality, Product management, Cart and checkout, Payment integration, Order management, Inventory management, Admin dashboard, Shipping and delivery, Security requirements, Deliverables, Timeline, Budget, Open questions |
| **AI/ML Project** (`ai_ml`) | 15 | Problem statement, Project objective, Target users, Input data, Expected outputs, AI/ML functionality, Model requirements, Dataset requirements, Evaluation metrics, API/integration requirements, Deployment requirements, Deliverables, Timeline, Budget, Open questions |

Each generated field tracks an editable value and status (`Confirmed`, `Unclear`, or `To be confirmed`), keeping `project_brief` populated in parallel for backward API compatibility.

---

## API Documentation

Base URL (Local): `http://127.0.0.1:8000` | Base URL (Production): `https://briefready-api-q81q.onrender.com`

### `GET /`
Returns root API metadata (`service`, `product`, `version`, `analysis_mode`, `default_provider`, `selected_provider`, `endpoints`, and server metadata).

### `GET /api/health`
Returns service health and secret-free availability metadata for both `mock` and `gemini`:

```json
{
  "status": "ok",
  "service": "BriefReady API",
  "version": "0.3.0",
  "stage": "Stage 2.3",
  "analysis_mode": "mock_stage_1",
  "default_provider": "mock",
  "ai_provider_configured": true,
  "selected_provider": "mock",
  "provider_configured": true,
  "provider_status": "available",
  "providers": {
    "mock": {
      "available": true,
      "configured": true,
      "status": "available",
      "label": "Mock Analysis (Demo)",
      "is_mock": true
    },
    "gemini": {
      "available": true,
      "configured": true,
      "status": "configured",
      "label": "Google Gemini (Live AI)",
      "is_mock": false
    }
  }
}
```

### `GET /api/templates`
Returns all four project-specific brief templates (`website`, `mobile`, `ecommerce`, `ai_ml`) with their field keys and display labels.

### `POST /api/analyze`
Analyzes a client request using `provider` (`mock` default or `gemini`), optional `input_language` (`auto`, `en`, `hi`, `te`, `es`, `fr`), optional `output_language` (`en`, `original`, `hi`, `te`, `es`, `fr`), and optional `project_type` (`auto`, `website`, `mobile`, `ecommerce`, `ai_ml`).

**Example Request:**
```json
{
  "request_text": "Build an e-commerce website with a product catalog, cart and checkout, and payment integration.",
  "provider": "gemini",
  "input_language": "auto",
  "output_language": "en",
  "project_type": "auto"
}
```

**Response Structure (`200 OK`):**
- `original_request`, `analysis_mode`, `is_mock`, `disclaimer`
- `confirmed_requirements`: `[{ id, title, explanation, original_quote, evidence_quotes, evidence_indicator }]`
- `unclear_requirements`: `[{ id, requirement, original_wording, why_clarification_needed }]`
- `missing_information`: `[{ id, missing_decision, why_it_matters, suggested_clarification }]`
- `project_brief`: `{ project_overview, project_objectives, scope_of_work, deliverables, features, constraints, timeline, responsibilities, acceptance_criteria }`
- `deliverables_checklist`: `[{ id, text, completed }]`
- `client_questions`: `[{ id, question, priority }]`
- `language_metadata`: `{ input_language_requested, detected_language, detected_language_name, is_mixed_language, output_language, output_language_name, detection_method }`
- `template_analysis`: `{ selected_template, suggested_template, suggestion_reason, template_label, fields: [{ key, label, value, status }] }`

### `POST /api/scope/compare`
Compares `original_request` (and optional `original_brief`) against `updated_request` using `mock` or `gemini`, with `input_language` and `output_language`. Identical requests short-circuit with `no_changes_detected: true` and `overall_impact: "None"` without consuming Gemini quota.

**Example Request:**
```json
{
  "original_request": "Build a website in 4 weeks with homepage and user login.",
  "updated_request": "Build a website in 2 weeks with homepage and payment integration.",
  "provider": "mock",
  "input_language": "auto",
  "output_language": "en"
}
```

**Response Structure (`200 OK`):**
- `original_request`, `updated_request`, `analysis_mode`, `is_mock`, `no_changes_detected`, `message`, `language_metadata`
- `summary`: `{ added_count, modified_count, removed_count, uncertain_count, overall_impact }`
- `added_requirements`, `modified_requirements`, `removed_requirements`, `uncertain_changes`

### Error Status Codes
- `422 Unprocessable Entity` — Request outside length bounds (`5`–`5,000` chars) or unsupported `provider` / language / template value.
- `429 Too Many Requests` — Gemini quota exhausted or sliding-window/concurrency limit reached.
- `502 Bad Gateway` — Upstream Gemini error, incomplete/blocked output, JSON/schema parse error, or repeated evidence grounding failure.
- `503 Service Unavailable` — `provider="gemini"` requested without configured `GEMINI_API_KEY` or `GEMINI_MODEL`.
- `500 Internal Server Error` — Unhandled server exception (secret-free generic message).

---

## Repository Structure

```text
BriefReady/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py                     # FastAPI endpoints & error translation
│   │   ├── core/
│   │   │   ├── config.py                     # Pydantic environment settings
│   │   │   └── logging.py                    # Secret-redacting JSON logger
│   │   ├── schemas/
│   │   │   ├── analysis_draft.py             # Shared ID-free provider draft schemas
│   │   │   ├── request.py                    # AnalyzeRequest & ScopeCompareRequest
│   │   │   └── response.py                   # API response schemas
│   │   ├── services/
│   │   │   ├── providers/
│   │   │   │   ├── base.py                   # BaseAnalysisProvider, prompts & retry feedback
│   │   │   │   ├── gemini_provider.py        # Official google-genai async adapter
│   │   │   │   ├── mock_provider.py          # Deterministic mock adapter
│   │   │   │   └── provider_factory.py       # Explicit per-request provider selection
│   │   │   ├── analysis_service.py           # Orchestration, guard & bounded Gemini retry
│   │   │   ├── grounding_validator.py        # Exact substring checks & field sanitization
│   │   │   ├── language_service.py           # Language detection & localized labels
│   │   │   ├── mock_analysis.py              # Multilingual deterministic analyzer
│   │   │   ├── rate_limiter.py               # Gemini concurrency & rate-limit guard
│   │   │   ├── scope_service.py              # Scope comparison engine & validator
│   │   │   └── template_registry.py          # Project brief template catalog & matcher
│   │   └── main.py                           # FastAPI app & CORS middleware
│   ├── tests/
│   │   ├── test_api.py                       # Core API & regression tests
│   │   ├── test_grounding_regression.py      # Multi-quote, retry & multilingual grounding tests
│   │   ├── test_providers.py                 # Mocked Gemini, safety & logging tests
│   │   └── test_round3.py                    # Scope, multilingual & template tests
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── public/
│   │   └── briefready-logo.webp.png          # Brand logo & favicon asset
│   ├── src/
│   │   ├── components/
│   │   │   ├── ClientQuestions.jsx
│   │   │   ├── ConfirmedRequirements.jsx
│   │   │   ├── DeliverablesChecklist.jsx
│   │   │   ├── ExampleRequests.jsx
│   │   │   ├── Header.jsx
│   │   │   ├── MissingInformation.jsx
│   │   │   ├── ProjectBrief.jsx
│   │   │   ├── RequestInput.jsx
│   │   │   ├── ScopeComparison.jsx
│   │   │   ├── SummaryCards.jsx
│   │   │   └── UnclearRequirements.jsx
│   │   ├── hooks/
│   │   │   ├── useLocalStorageDraft.js       # Draft, preference & scope history persistence
│   │   │   └── useSessionProvider.js         # Session-scoped provider choice
│   │   ├── services/
│   │   │   └── api.js                        # Timeout-aware fetch client & validators
│   │   ├── pages/
│   │   │   └── Workspace.jsx                 # Main workspace & tab orchestration
│   │   ├── utils/
│   │   │   ├── formatters.js                 # Brief/checklist/scope export formatters
│   │   │   └── providerSelection.js          # Provider metadata & defaults
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── tests/
│   │   ├── providerSelection.test.mjs
│   │   └── round3Helpers.test.mjs
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md
```

---

## Local Installation and Setup

Instructions below use Windows PowerShell (adapt `.venv/bin/activate` for macOS/Linux):

### 1. Clone the Repository
```powershell
git clone https://github.com/MohammadNajreAlam786/BriefReady.git
cd BriefReady
```

### 2. Backend Setup & Startup
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Add your Gemini key to `backend/.env` if you want to run live Gemini analysis (optional — Mock Analysis works with an empty key), then start Uvicorn:

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 3. Frontend Setup & Startup
Open a second terminal at the repository root:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open **http://localhost:5173/** in your browser.

---

## Environment Variables

### Backend (`backend/.env.example`)

| Variable | Default / Example | Purpose |
| :--- | :--- | :--- |
| `APP_NAME` | `BriefReady API` | Service display name |
| `APP_VERSION` | `0.3.0` | API semantic version |
| `APP_ENV` | `development` | Environment label |
| `APP_STAGE` | `Stage 2.3` | Internal backend stage label |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated allowed frontend origins |
| `MIN_REQUEST_LENGTH` | `5` | Minimum accepted characters |
| `MAX_REQUEST_LENGTH` | `5000` | Maximum accepted characters |
| `DEFAULT_PROVIDER` | `mock` | Default provider (`mock` or `gemini`) |
| `AI_TIMEOUT_SECONDS` | `45` | Async timeout for Gemini requests |
| `GEMINI_API_KEY` | *(empty placeholder)* | Google AI Studio API key (**backend only**) |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | Target Gemini model ID |
| `GEMINI_MAX_CONCURRENT_REQUESTS` | `3` | Max simultaneous Gemini calls per worker |
| `GEMINI_RATE_LIMIT_REQUESTS` | `20` | Sliding-window Gemini request cap |
| `GEMINI_RATE_LIMIT_WINDOW_SECONDS` | `60` | Sliding-window duration in seconds |

### Frontend (`frontend/.env.example`)

| Variable | Default / Example | Purpose |
| :--- | :--- | :--- |
| `VITE_API_BASE_URL` | `http://127.0.0.1:8000` | FastAPI backend base URL |
| `VITE_API_TIMEOUT_MS` | `50000` | Request abort timeout in milliseconds |
| `VITE_MAX_REQUEST_LENGTH` | `5000` | Client-side character limit |

---

## Production Deployment

| Component | Platform | Root Directory | Build / Start Command | Production URL |
| :--- | :--- | :--- | :--- | :--- |
| **Frontend** | Vercel | `frontend` | `npm run build` (`dist/`) | https://brief-ready-coral-one.vercel.app |
| **Backend** | Render | `backend` | `pip install -r requirements.txt` <br> `uvicorn app.main:app --host 0.0.0.0 --port $PORT` | https://briefready-api-q81q.onrender.com |

- Set `CORS_ORIGINS=https://brief-ready-coral-one.vercel.app` on Render.
- Set `VITE_API_BASE_URL=https://briefready-api-q81q.onrender.com` on Vercel.
- **Never** store `GEMINI_API_KEY` in Vercel or any `VITE_` environment variable.

---

## Testing and Verification

### Automated Test Commands
```powershell
# Backend test suite
cd backend
.\.venv\Scripts\python -m pytest -v

# Frontend unit tests & production build
cd ..\frontend
node --test tests/*.mjs
npm run build
```

### Last Recorded Verification Results

| Check | Scope & Condition | Last Recorded Result |
| :--- | :--- | :--- |
| **Backend Automated Suite** (`pytest -v`) | API contracts, grounding & multi-quote validation, bounded retry, rate limiting, scope comparison, multilingual analysis, and project templates (**Gemini tests use mocked SDK clients**) | **44 / 44 passed** |
| **Frontend Unit Tests** (`node --test tests/*.mjs`) | Session provider defaults, template/language option lists, brief & scope report export helpers | **6 / 6 passed** |
| **Frontend Production Build** (`npm run build`) | Full Vite bundle verification | **Passed** |
| **Live Gemini Manual Test** | Separate manual verification against the live Google Gemini API in the local environment (`gemini-3.1-flash-lite`) | **Passed** |

*Note: Automated tests mock external Gemini SDK calls so CI and local runs require no paid API credits. Live Gemini behavior was verified separately via manual local testing.*

---

## Security and Privacy

- **Backend-Only Credentials:** `GEMINI_API_KEY` lives exclusively on the backend and is excluded from frontend bundles, `/api/health`, and HTTP error details.
- **Secret-Redacting Structured Logs:** `backend/app/core/logging.py` outputs JSON logs while redacting `api_key`, `authorization`, `x-goog-api-key`, `AIza...` keys, and `Bearer` tokens.
- **Prompt-Injection Defense:** Client text is wrapped inside explicit delimiters (`<client_request>`, `<original_request>`, `<updated_request>`) with system rules treating client input strictly as untrusted data.
- **External AI Data Notice:** Running **Mock Analysis** keeps all text on the backend with zero third-party AI calls. Selecting **Google Gemini** transmits submitted request text to Google's Gemini API under Google's applicable API terms; avoid submitting confidential or NDA-restricted client material unless permitted.

---

## Known Limitations

- **Gemini Free-Tier Quotas:** Shared live AI usage is bounded by Google Gemini free-tier rate limits and upstream availability (`429` / `503`).
- **Render Cold Starts:** Free-tier hosting spins down after inactivity, causing an initial wake-up delay on the first request.
- **In-Memory Rate Limiting:** `GeminiTrafficGuard` tracks concurrency and request windows per backend worker process; multi-worker horizontal scaling would require a shared store such as Redis.
- **Browser-Local Storage Only:** Drafts, preferences, and scope comparison history reside in browser `localStorage`/`sessionStorage`; there is no authentication, server database, or cross-device sync.
- **Human Review Still Required:** Generated briefs remain draft starting points. Users should always verify requirements and open questions before committing timelines or pricing.

---

## Future Improvements

The following capabilities are planned future directions and are **not yet implemented**:

- **Export to Markdown / PDF / DOCX** directly from the workspace toolbar.
- **Shared Redis-Backed Rate Limiting** for multi-worker production scaling.
- **Workspace Version History** with optional authenticated persistence across devices.
- **Custom User-Defined Brief Templates** beyond the four built-in project categories.

---

## License

No `LICENSE` file is currently present in this repository. All rights remain reserved by the repository author until an open-source license file is added.
