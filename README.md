# BriefReady

**Turn unclear requests into clear project briefs.**

BriefReady is an AI-powered project requirement clarification platform that transforms vague, unstructured client messages into structured, editable project briefs. Built for freelancers, software developers, UI/UX designers, and small teams, it separates:

- **Confirmed requirements** backed by exact quotations from the client's original request.
- **Unclear or ambiguous requirements** that preserve the vague wording needing follow-up.
- **Missing project information** covering omitted scope, timeline, budget, content, and acceptance decisions.

From that analysis, BriefReady generates an editable nine-section project brief, an interactive deliverables checklist, and prioritized clarification questions so teams can resolve misunderstandings before development begins.

---

## Live Project Links

| Resource              | URL                                                 |
| :-------------------- | :-------------------------------------------------- |
| **Live Website**      | https://brief-ready-coral-one.vercel.app            |
| **GitHub Repository** | https://github.com/MohammadNajreAlam786/BriefReady  |
| **Backend API**       | https://briefready-api-q81q.onrender.com            |
| **API Health Check**  | https://briefready-api-q81q.onrender.com/api/health |

---

## Problem Statement

> "Client requests often leave important scope decisions unanswered."

BriefReady is designed to turn vague project requests into clear, reviewable briefs that highlight confirmed requirements, ambiguous wording, missing details, and client clarification questions.

Clients frequently send early project inquiries over email or chat with requests such as *"Build a modern website quickly with an attractive design and contact form."* While that message states a high-level intent, it leaves critical decisions unanswered—page count, exact deadline, content ownership, design references, form fields, and completion criteria.

When teams guess or assume answers to those gaps, the communication disconnect leads to:

- **Scope ambiguity** between what the client imagined and what the developer plans to build.
- **Incorrect estimates** caused by hidden functional complexity.
- **Clarification loops** spread across repeated back-and-forth messages.
- **Avoidable rework** when unstated expectations surface mid-project.
- **Delivery delays** from missing content, assets, or late requirement changes.
- **Misaligned expectations** at review and handoff.

BriefReady addresses the step before work begins by making what is confirmed, what is ambiguous, and what is missing explicitly visible in one editable workspace.

---

## Target Users

| User Group                  | Core Need                                                                           | How BriefReady Helps                                                                         |
| :-------------------------- | :---------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------- |
| **Freelancers**             | Understand scope boundaries before quoting or committing to a deadline.             | Produces a concise draft brief, unresolved gaps, and copy-ready client questions.            |
| **Software Developers**     | Separate explicitly stated deliverables from assumptions.                           | Grounds every confirmed item with a verbatim quote and marks gaps as `To be confirmed`.      |
| **Small Development Teams** | Align engineers, designers, and stakeholders around one shared baseline.            | Provides a single structured brief and interactive checklist from one pasted message.        |
| **UI/UX Designers**         | Unpack subjective aesthetic terms such as *"modern"*, *"clean"*, or *"attractive"*. | Flags ambiguous wording in **Unclear Requirements** and prompts for visual references.       |
| **Project Managers**        | Track missing decisions, deliverables, and client follow-ups.                       | Organizes prioritized clarification questions (`High`, `Medium`, `Low`) and readiness items. |

---

## Key Features

### Client Request Input
- Large multi-line text area for pasting raw client emails or chat messages (`5` to `5,000` characters, enforced on both frontend and backend).
- Live character counter with near-limit and over-limit validation feedback.
- Three selectable example client requests (Website Development, Mobile Application, and E-Commerce Development) to test the workflow immediately.
- **Clear Input** action and **Analyze Request** submission with loading state and inline validation.

### Selectable Analysis Providers

Users can choose which provider runs each request directly inside the workspace:

- **Mock Analysis (Demo — Default):** Selected by default whenever a new browser session opens. Runs deterministic rule-based analysis on the backend without calling any external AI API, making it reliable for demos, previews, and testing even when live AI quotas are exhausted.
- **Google Gemini (Live AI):** Uses Google's official `google-genai` Python SDK with structured Pydantic output (`AnalysisDraft`) and a backend-managed `GEMINI_API_KEY`. A notice informs users that free-tier quotas and rate limits apply.

If a Gemini request fails (due to quota exhaustion, service overload, timeout, or invalid output), BriefReady displays a clear error message, preserves the user's request text, and **never silently falls back to Mock Analysis**.

### Three-Way Requirement Classification

- **Confirmed Requirements:** Displays requirement title, short explanation, exact verbatim quotation from the original request, and an evidence indicator (`Exact phrase matched in request`).
- **Unclear Requirements:** Displays the ambiguous requirement label, exact original wording from the request, and an explanation of why clarification is needed.
- **Missing Information:** Highlights omitted project decisions (such as number of pages, exact deadline, budget and constraints, content provider, design references and UX expectations, contact form fields, booking workflow rules, and acceptance criteria), why each matters, and a suggested client clarification prompt.

### Generated Project Brief
Generates an editable nine-section brief where any field without explicit support in the client request remains marked **`To be confirmed`**:

1. Project Overview
2. Project Objectives
3. Scope of Work
4. Deliverables
5. Features
6. Constraints
7. Timeline
8. Responsibilities
9. Acceptance Criteria

### Smart Scope-Change Detection
- Dedicated **Scope Detection** workspace tab to compare an **Original Client Request** against an **Updated Client Request** (including loading the current analysis request directly).
- Identifies four structured change categories with **High**, **Medium**, and **Low** priorities:
  - **Added Requirements** (present only in the updated request).
  - **Modified Requirements** (genuine scope, quantity, timeline, budget, or platform changes — paraphrases and synonyms are protected against false positives).
  - **Removed Requirements** (present in the original request but dropped from the revision).
  - **Uncertain Changes** (ambiguous wording edits flagged without fabricating functional changes).
- Displays overall scope impact (`None`, `Low`, `Medium`, `High`), side-by-side comparisons, exact verbatim evidence quotes, a copyable **Scope Change Report**, and **LocalStorage Session Comparison History**.
- Identical requests short-circuit cleanly with `No concrete scope changes detected` without unnecessary AI API calls.

### Multilingual Requirement Analysis
- Input language selector supporting **Auto-detect**, **English**, **Hindi**, **Telugu**, **Spanish**, and **French**, including **mixed-language** requests (e.g., Devanagari Hindi or Telugu combined with English feature terms).
- Output language selector supporting **English** or **Match Request Language**, returning detected/output language metadata (`language_metadata`).
- Preserves exact **untranslated verbatim quotes** (`original_quote` / `original_wording`) directly from the source request regardless of the selected brief output language.

### Project-Specific Brief Templates
- Four domain-specialized brief templates selectable manually or auto-suggested from request wording (`GET /api/templates` & `project_type` option):
  1. **Website Development** (13 fields: Project overview through Open questions).
  2. **Mobile Application** (14 fields including Target platform, User roles, Authentication, Notifications).
  3. **E-commerce Platform** (15 fields including Catalog, Cart and checkout, Payment integration, Inventory, Admin dashboard, Shipping, Security).
  4. **AI/ML Project** (15 fields including Problem statement, Input data, Expected outputs, AI/ML functionality, Model & dataset requirements, Evaluation metrics, API & deployment).
- Interactive template switcher directly inside the generated brief header allows regenerating the brief for another category without losing the original request.
- Every template field tracks editable text and status (**`Confirmed`**, **`Unclear`**, **`To be confirmed`**), defaulting unsupported fields to `To be confirmed`.

### Deliverables Checklist
- Interactive completion checkboxes with a live progress bar (`X of Y completed`).
- Add new checklist items, edit existing items inline, and delete items.

### Client Clarification Questions
- Editable question text for every generated question.
- Priority selector supporting **High**, **Medium**, and **Low** priority labels.
- One-click **Copy Question** per item and **Copy All Questions**.

### Additional Workspace Capabilities
- **Copy Actions From Live State:** Copy Complete Brief, Copy Checklist, and Copy Client Questions always export the user's latest edited content rather than the raw initial response, with clipboard fallback handling.
- **Browser Draft Persistence:** Automatically saves the active request, brief edits, checklist state, and questions in browser `localStorage`, while storing the selected provider in `sessionStorage` so new browser sessions always reset to `mock`.
- **New Analysis Reset:** Clears the active draft and returns focus to the request editor.
- **Independent API Status Badge:** Header indicator (`API Connected` / `API Offline`) reflects backend reachability independently of whether Gemini is configured or rate-limited.
- **Responsive Design:** Adapts cleanly across desktop, tablet, and mobile viewports.

---

## Complete Product Workflow

1. **Open BriefReady** in the browser (new sessions initialize with Mock Analysis selected).
2. **Paste a client project request** into the editor (or choose one of the three example requests).
3. **Select a provider** (**Mock Analysis** or **Google Gemini**) before submitting.
4. **Click Analyze Request** to send `POST /api/analyze` to the FastAPI backend.
5. **Review Confirmed Requirements** and verify the exact supporting quotes from the original request.
6. **Review Unclear Requirements** to see which subjective or unbounded phrases need follow-up.
7. **Review Missing Information** to identify omitted decisions and suggested questions.
8. **Examine the Generated Project Brief**, noting all fields marked `To be confirmed`.
9. **Edit brief fields** directly as scope details are clarified.
10. **Update the Deliverables Checklist** by checking off, adding, editing, or deleting items.
11. **Edit and prioritize Client Clarification Questions** (`High`, `Medium`, `Low`).
12. **Copy the outputs** (complete brief, checklist, individual questions, or all questions) to share with the client.

> **Human-in-the-loop principle:** BriefReady produces an editable first draft to organize clarification. The user remains responsible for reviewing, editing, and confirming all requirements before quoting, committing to timelines, or messaging a client.

---

## System Architecture

BriefReady separates presentation, request orchestration, AI provider adapters, and deterministic grounding verification into distinct layers:

```mermaid
flowchart TD
    User["User (Browser)"] --> Frontend["Vercel Frontend (React + Vite + Tailwind CSS)"]
    Frontend -->|"POST /api/analyze (request, provider, language, template)"| API["Render Backend (FastAPI + Pydantic)"]
    Frontend -->|"POST /api/scope/compare & GET /api/templates"| API
    API --> Factory["Provider Factory (Strict Request Selection)"]
    Factory -->|"provider = mock (default)"| Mock["MockAnalysisProvider & Scope Engine"]
    Factory -->|"provider = gemini"| Guard["GeminiTrafficGuard (Concurrency + Rate Limit)"]
    Guard --> Gemini["GeminiAnalysisProvider (google-genai SDK)"]
    Mock --> Draft["Shared AnalysisDraft / ScopeCompareDraft Schemas"]
    Gemini --> Draft
    Draft --> Validator["Shared Grounding Validators (Exact Quotes, Template/Brief Sanitization, Backend IDs)"]
    Validator --> Response["Validated AnalyzeResponse / ScopeCompareResponse JSON"]
    Response --> Workspace["BriefReady Workspace (Editable Templates, Multilingual Briefs, Scope History)"]
```

---

## Repository Structure

```text
BriefReady/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py                  # GET /, /api/health, /api/templates, POST /api/analyze & /api/scope/compare
│   │   ├── core/
│   │   │   ├── config.py                  # Environment settings & limits
│   │   │   └── logging.py                 # Secret-redacting JSON structured logging
│   │   ├── schemas/
│   │   │   ├── analysis_draft.py          # Shared internal draft schemas (AnalysisDraft, ScopeCompareDraft)
│   │   │   ├── request.py                 # AnalyzeRequest & ScopeCompareRequest validation
│   │   │   └── response.py                # AnalyzeResponse, ScopeCompareResponse, TemplatesListResponse, HealthResponse
│   │   ├── services/
│   │   │   ├── providers/
│   │   │   │   ├── base.py                # BaseAnalysisProvider, exceptions, multilingual/scope prompt builders
│   │   │   │   ├── gemini_provider.py     # Official google-genai async structured output adapter
│   │   │   │   ├── mock_provider.py       # Deterministic mock analysis & scope adapter
│   │   │   │   └── provider_factory.py    # Explicit per-request provider selection
│   │   │   ├── analysis_service.py        # Orchestration, traffic guard & health reporting
│   │   │   ├── grounding_validator.py     # Exact quote checks, template/brief grounding & sequential IDs
│   │   │   ├── language_service.py        # Language detection, mixed-language checks & localized phrasing
│   │   │   ├── mock_analysis.py           # Deterministic multilingual mock extraction logic
│   │   │   ├── rate_limiter.py            # Shared Gemini concurrency & sliding-window guard
│   │   │   ├── scope_service.py           # Scope-change comparison engine & grounding validator
│   │   │   └── template_registry.py       # 4 project brief templates & auto-suggestion engine
│   │   └── main.py                        # FastAPI app & CORS configuration
│   ├── tests/
│   │   ├── test_api.py                    # Core API integration & regression suite
│   │   ├── test_grounding_regression.py   # Multi-quote, retry & multilingual grounding regression suite
│   │   ├── test_providers.py              # Mocked Gemini, safety, grounding & logging suite
│   │   └── test_round3.py                 # Scope detection, multilingual & template test suite
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── public/
│   │   └── briefready-logo.webp.png       # Official logo & favicon asset (PNG payload)
│   ├── src/
│   │   ├── components/
│   │   │   ├── ClientQuestions.jsx
│   │   │   ├── ConfirmedRequirements.jsx
│   │   │   ├── DeliverablesChecklist.jsx
│   │   │   ├── ExampleRequests.jsx
│   │   │   ├── Header.jsx
│   │   │   ├── MissingInformation.jsx
│   │   │   ├── ProjectBrief.jsx           # Template-aware editable brief + switcher
│   │   │   ├── RequestInput.jsx           # Request input, language/template controls & provider selector
│   │   │   ├── ScopeComparison.jsx        # Smart scope-change comparison workspace & history
│   │   │   ├── SummaryCards.jsx
│   │   │   └── UnclearRequirements.jsx
│   │   ├── hooks/
│   │   │   ├── useLocalStorageDraft.js    # Persistent draft, preferences & scope history state
│   │   │   └── useSessionProvider.js      # Session-scoped provider selection (defaults to mock)
│   │   ├── pages/
│   │   │   └── Workspace.jsx              # Main application workspace & tab coordinator
│   │   ├── services/
│   │   │   └── api.js                     # Timeout-aware API client & response validators
│   │   ├── utils/
│   │   │   ├── formatters.js              # Copy/export formatters, language/template options & examples
│   │   │   └── providerSelection.js       # Provider option metadata & session helpers
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── tests/
│   │   ├── providerSelection.test.mjs     # Node.js unit tests for provider selection
│   │   └── round3Helpers.test.mjs         # Node.js unit tests for Round 3 exports & options
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md
```

---

## Technology Stack

| Layer                    | Technologies Used (Verified in `package.json` & `requirements.txt`)                                                                                |
| :----------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Frontend**             | React (`^19.0.0`), Vite (`^6.1.0`), JavaScript (ES Modules), Tailwind CSS (`^4.0.0` + `@tailwindcss/vite`), Lucide React (`^0.475.0`), HTML5, CSS3 |
| **Backend**              | Python, FastAPI (`>=0.115.0`), Uvicorn (`>=0.32.0`), Pydantic (`>=2.10.0`), python-dotenv (`>=1.0.1`), HTTPX (`>=0.28.0`)                          |
| **AI & Analysis**        | Google Gemini API via official `google-genai` (`==3.9.0`) SDK, Deterministic Mock Analysis Engine                                                  |
| **Quality & Validation** | Pytest (`>=8.3.0`), Node.js built-in test runner (`node --test`), Shared Evidence-Grounding Validator                                              |
| **Deployment**           | GitHub, Vercel (Frontend), Render (Backend)                                                                                                        |

---

## API Documentation

### `GET /`
Returns root API metadata (`service`, `product`, `version`, `analysis_mode`, `default_provider`, `selected_provider`, `endpoints`, plus internal diagnostic fields) without exposing secrets.

### `GET /api/health`
Returns backend health, internal diagnostic version/stage metadata, default provider (`"mock"`), and secret-free availability for both `mock` and `gemini`.

**Example response (`200 OK`):**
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
Returns the catalog of all supported project-specific brief templates (`website`, `mobile`, `ecommerce`, `ai_ml`) along with their ordered field keys and labels.

### `POST /api/analyze`
Analyzes a client project request using the explicitly selected provider (`mock` or `gemini`), optional language settings (`input_language`: `auto|en|hi|te|es|fr`, `output_language`: `en|original|hi|te|es|fr`), and optional project template (`project_type`: `auto|website|mobile|ecommerce|ai_ml`). If omitted, `provider` defaults to **`mock`**, `input_language` defaults to **`auto`**, `output_language` defaults to **`en`**, and `project_type` defaults to **`auto`**.

**Request body (Mock with multilingual & template settings):**
```json
{
  "request_text": "Build a restaurant website with a homepage, menu page, online booking and contact form.",
  "provider": "mock",
  "input_language": "auto",
  "output_language": "en",
  "project_type": "auto"
}
```

**Request body (Gemini):**
```json
{
  "request_text": "Build a restaurant website with a homepage, menu page, online booking and contact form.",
  "provider": "gemini",
  "input_language": "auto",
  "output_language": "en",
  "project_type": "auto"
}
```

**Response fields (`200 OK`):**
- `original_request` (`string`)
- `analysis_mode` (`"mock_stage_1"` or `"gemini"`)
- `is_mock` (`boolean`)
- `disclaimer` (`string`)
- `confirmed_requirements` (`[{ id, title, explanation, original_quote, evidence_indicator }]`)
- `unclear_requirements` (`[{ id, requirement, original_wording, why_clarification_needed }]`)
- `missing_information` (`[{ id, missing_decision, why_it_matters, suggested_clarification }]`)
- `project_brief` (`{ project_overview, project_objectives, scope_of_work, deliverables, features, constraints, timeline, responsibilities, acceptance_criteria }`)
- `deliverables_checklist` (`[{ id, text, completed }]`)
- `client_questions` (`[{ id, question, priority }]`)
- `language_metadata` (`{ input_language_requested, detected_language, detected_language_name, is_mixed_language, output_language, output_language_name, detection_method }`)
- `template_analysis` (`{ selected_template, suggested_template, suggestion_reason, template_label, fields: [{ key, label, value, status }] }`)

### `POST /api/scope/compare`
Compares an `original_request` (and optional `original_brief`) against an `updated_request` using `mock` or `gemini`, identifying grounded **Added**, **Modified**, **Removed**, and **Uncertain** changes with verbatim quotes, priority labels, and overall scope impact (`None`, `Low`, `Medium`, `High`). Identical requests immediately return a zero-change response without calling Gemini.

**Error status codes:**
- `422 Unprocessable Entity` — Empty, too-short (`< 5` chars), or over-limit (`> 5,000` chars) `request_text`, or unsupported `provider` value.
- `429 Too Many Requests` — Gemini API quota exhausted or backend sliding-window/concurrency limit reached.
- `502 Bad Gateway` — Upstream Gemini error (`503`/`504`/network/auth/block), structured output parse failure, or grounding validation failure.
- `503 Service Unavailable` — `provider="gemini"` requested while `GEMINI_API_KEY` or `GEMINI_MODEL` is not configured on the backend.
- `500 Internal Server Error` — Unexpected unhandled server exception (generic message returned; details logged safely server-side).

---

## Local Installation and Setup (Windows PowerShell)

### 1. Clone Repository

```powershell
git clone https://github.com/MohammadNajreAlam786/BriefReady.git
cd BriefReady
```

### 2. Backend Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create `backend/.env` (never commit this file):

```env
DEFAULT_PROVIDER=mock
AI_TIMEOUT_SECONDS=45
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.1-flash-lite
GEMINI_MAX_CONCURRENT_REQUESTS=3
GEMINI_RATE_LIMIT_REQUESTS=20
GEMINI_RATE_LIMIT_WINDOW_SECONDS=60
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

**How to get a Gemini API key:**
1. Open [Google AI Studio](https://aistudio.google.com/) and sign in with your Google account.
2. Navigate to **Get API key** and create an API key in a Google Cloud project.
3. Paste the key into `GEMINI_API_KEY` inside `backend/.env`. (If you leave `GEMINI_API_KEY` empty, Mock Analysis still works normally.)

### 3. Start Backend

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 4. Frontend Setup

Open a second PowerShell terminal from the repository root:

```powershell
cd frontend
npm install
```

Create `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
VITE_API_TIMEOUT_MS=50000
VITE_MAX_REQUEST_LENGTH=5000
```

### 5. Start Frontend

```powershell
npm run dev
```

Open **http://localhost:5173/** in your browser.

---

## Production Deployment

### Frontend — Vercel

| Setting              | Value                                    |
| :------------------- | :--------------------------------------- |
| **Production URL**   | https://brief-ready-coral-one.vercel.app |
| **Platform**         | Vercel                                   |
| **Root Directory**   | `frontend`                               |
| **Build Command**    | `npm run build`                          |
| **Output Directory** | `dist`                                   |

**Vercel Environment Variables:**
```env
VITE_API_BASE_URL=https://briefready-api-q81q.onrender.com
VITE_API_TIMEOUT_MS=50000
VITE_MAX_REQUEST_LENGTH=5000
```

> **Security rule:** Keep `GEMINI_API_KEY` exclusively on the Render backend. Never add `GEMINI_API_KEY` or any API secret to Vercel frontend environment variables.

### Backend — Render

| Setting            | Value                                              |
| :----------------- | :------------------------------------------------- |
| **Production URL** | https://briefready-api-q81q.onrender.com           |
| **Platform**       | Render                                             |
| **Root Directory** | `backend`                                          |
| **Build Command**  | `pip install -r requirements.txt`                  |
| **Start Command**  | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |

**Render Environment Variables:**
```env
DEFAULT_PROVIDER=mock
AI_TIMEOUT_SECONDS=45
GEMINI_API_KEY=<configured-secret-on-render>
GEMINI_MODEL=gemini-3.1-flash-lite
GEMINI_MAX_CONCURRENT_REQUESTS=3
GEMINI_RATE_LIMIT_REQUESTS=20
GEMINI_RATE_LIMIT_WINDOW_SECONDS=60
CORS_ORIGINS=https://brief-ready-coral-one.vercel.app
```

**Production CORS & Free-Tier Notes:**
- `CORS_ORIGINS` restricts cross-origin requests to the Vercel frontend origin (`https://brief-ready-coral-one.vercel.app`).
- On Render's free tier, the backend service may spin down after inactivity, causing a cold-start delay on the first request (`GET /api/health` or `POST /api/analyze`).
- Gemini free-tier API quotas apply across all visitors sharing the backend key.

---

### Running Automated Tests Locally

```powershell
# Backend automated test suite (Mock + Mocked Gemini SDK)
cd backend
.\.venv\Scripts\python -m pytest -v

# Frontend unit tests & production bundle build
cd ..\frontend
node --test tests/*.mjs
npm run build
```

### Verified Local & Previous Production Checks

- **Backend Automated Tests (`python -m pytest -v`):** **44 / 44 passed** (9 core API/regression + 15 mocked Gemini/provider/safety + 13 Round 3 scope/multilingual/template + 7 grounding regression tests).
- **Frontend Unit Tests (`node --test tests/*.mjs`):** **6 / 6 passed** (session provider selection + Round 3 export/template/scope helpers).
- **Frontend Production Build (`npm run build`):** Passed cleanly (`vite build`).
- **Round 2 Live Deployment Baseline:** Previously verified on Vercel + Render (Mock & Gemini analysis, 8/8 manual QA checks). *Note: Round 3 additions above have been verified locally and via automated tests; redeploying updated frontend/backend builds updates the live URLs.*

---

## Security and Privacy Considerations

- **Server-Side API Credentials:** `GEMINI_API_KEY` is stored solely on the backend and is never sent to the frontend, exposed in `/api/health`, or included in error payloads.
- **Git Secret Exclusion:** `.gitignore` excludes `.env`, `backend/.env`, and `frontend/.env` from version control.
- **Secret-Safe Logging:** `backend/app/core/logging.py` emits single-line JSON logs while redacting `api_key`, `authorization`, `x-goog-api-key`, `AIza...` tokens, and `Bearer` credentials.
- **Request & Traffic Protection:** `AnalyzeRequest` enforces `5–5,000` character limits and strict `mock`/`gemini` provider literals. `GeminiTrafficGuard` applies bounded concurrency (`GEMINI_MAX_CONCURRENT_REQUESTS`) and sliding-window rate limiting (`GEMINI_RATE_LIMIT_REQUESTS` per `GEMINI_RATE_LIMIT_WINDOW_SECONDS`) to protect the shared backend key.
- **No Silent Fallback & Grounding Checks:** Live Gemini errors never silently return mock results, and `grounding_validator.py` verifies exact verbatim quotes before returning confirmed items.
- **External AI Data Handling Notice:** Choosing **Mock Analysis** executes locally on the backend without calling any external AI service. Choosing **Google Gemini** sends the submitted request text to Google's Gemini API for processing under Google's current free-tier API terms; users should remove confidential, personal, or NDA-restricted client information before submitting requests to Live AI. BriefReady is a hackathon MVP and does not claim enterprise compliance certifications.

---

## Known Limitations

- **Gemini Free-Tier Quotas:** Shared live AI requests are subject to Google Gemini free-tier rate limits, daily request quotas, and occasional upstream demand spikes (`503 UNAVAILABLE`).
- **Render Free-Tier Cold Starts:** The Render backend may sleep after periods of inactivity, introducing a startup delay on the first request after idle periods.
- **Per-Process In-Memory Limiter:** `GeminiTrafficGuard` stores concurrency and rate-limit state in memory per worker process; multi-worker deployments do not share rate-limit counters without an external store such as Redis.
- **Browser-Local Persistence Only:** Drafts persist in browser `localStorage` and session provider choices in `sessionStorage`; there are no user accounts, server-side database, or cross-device sync.
- **Human Review Required:** Live AI output quality varies with input clarity, and deterministic brief sanitization conservatively falls back to `To be confirmed` when phrasing does not match explicit evidence patterns. Users must review and edit every generated brief before relying on it.
- **Logo Filename on Disk:** The official logo asset in `frontend/public/` is stored as `briefready-logo.webp.png` (PNG image payload) and referenced directly by `index.html` and `Header.jsx`.

---

## Round 3 Implemented Upgrades

All three promised Round 3 improvements are now implemented in the codebase:

1. **Smart Scope-Change Detection (`POST /api/scope/compare`, `ScopeComparison.jsx`):** Compares original and updated requests to highlight Added, Modified, Removed, and Uncertain changes with exact evidence quotes, priority tags, session history, and copyable reports while preventing paraphrase false positives.
2. **Multilingual Requirement Analysis (`language_service.py`, Request/Output Language controls):** Supports auto-detection plus English, Hindi, Telugu, Spanish, French, and mixed-language inputs while keeping source quotes verbatim and untranslated.
3. **Project-Specific Brief Templates (`GET /api/templates`, `template_registry.py`, `ProjectBrief.jsx`):** Supports auto-suggested and manually switchable domain briefs for **Website Development**, **Mobile Application**, **E-commerce Platform**, and **AI/ML Project**.
