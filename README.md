# BriefReady

**Turn unclear requests into clear project briefs.**

BriefReady is an AI-powered project requirement clarification platform that transforms vague, unstructured client messages into structured, editable project briefs. Built for freelancers, software developers, UI/UX designers, and small teams, it separates:

- **Confirmed requirements** backed by exact quotations from the client's original request.
- **Unclear or ambiguous requirements** that preserve the vague wording needing follow-up.
- **Missing project information** covering omitted scope, timeline, budget, content, and acceptance decisions.

From that analysis, BriefReady generates an editable nine-section project brief, an interactive deliverables checklist, and prioritized clarification questions so teams can resolve misunderstandings before development begins.

---

## Live Project Links

| Resource | URL |
| :--- | :--- |
| **Live Website** | https://brief-ready-coral-one.vercel.app |
| **GitHub Repository** | https://github.com/MohammadNajreAlam786/BriefReady |
| **Backend API** | https://briefready-api-q81q.onrender.com |
| **API Health Check** | https://briefready-api-q81q.onrender.com/api/health |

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

| User Group | Core Need | How BriefReady Helps |
| :--- | :--- | :--- |
| **Freelancers** | Understand scope boundaries before quoting or committing to a deadline. | Produces a concise draft brief, unresolved gaps, and copy-ready client questions. |
| **Software Developers** | Separate explicitly stated deliverables from assumptions. | Grounds every confirmed item with a verbatim quote and marks gaps as `To be confirmed`. |
| **Small Development Teams** | Align engineers, designers, and stakeholders around one shared baseline. | Provides a single structured brief and interactive checklist from one pasted message. |
| **UI/UX Designers** | Unpack subjective aesthetic terms such as *"modern"*, *"clean"*, or *"attractive"*. | Flags ambiguous wording in **Unclear Requirements** and prompts for visual references. |
| **Project Managers** | Track missing decisions, deliverables, and client follow-ups. | Organizes prioritized clarification questions (`High`, `Medium`, `Low`) and readiness items. |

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
    Frontend -->|"POST /api/analyze (request_text, provider)"| API["Render Backend (FastAPI + Pydantic)"]
    API --> Factory["Provider Factory (Strict Request Selection)"]
    Factory -->|"provider = mock (default)"| Mock["MockAnalysisProvider"]
    Factory -->|"provider = gemini"| Guard["GeminiTrafficGuard (Concurrency + Rate Limit)"]
    Guard --> Gemini["GeminiAnalysisProvider (google-genai SDK)"]
    Mock --> Draft["Shared AnalysisDraft Schema (No Model IDs)"]
    Gemini --> Draft
    Draft --> Validator["Shared Grounding Validator (Exact Quotes, Brief Sanitization, Backend IDs)"]
    Validator --> Response["Validated AnalyzeResponse JSON"]
    Response --> Workspace["Editable BriefReady Workspace (LocalStorage Drafts)"]
```

---

## Repository Structure

```text
BriefReady/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py                  # GET /, GET /api/health, POST /api/analyze
│   │   ├── core/
│   │   │   ├── config.py                  # Environment settings & limits
│   │   │   └── logging.py                 # Secret-redacting JSON structured logging
│   │   ├── schemas/
│   │   │   ├── analysis_draft.py          # Shared internal draft schema (ID-free)
│   │   │   ├── request.py                 # AnalyzeRequest validation (text + provider)
│   │   │   └── response.py                # AnalyzeResponse, HealthResponse, ProviderAvailability
│   │   ├── services/
│   │   │   ├── providers/
│   │   │   │   ├── base.py                # BaseAnalysisProvider, exceptions, safe prompt builder
│   │   │   │   ├── gemini_provider.py     # Official google-genai async structured output adapter
│   │   │   │   ├── mock_provider.py       # Deterministic mock adapter
│   │   │   │   └── provider_factory.py    # Explicit per-request provider selection
│   │   │   ├── analysis_service.py        # Orchestration & health status reporting
│   │   │   ├── grounding_validator.py     # Exact quote checks, brief grounding & sequential IDs
│   │   │   ├── mock_analysis.py           # Deterministic mock extraction logic
│   │   │   └── rate_limiter.py            # Shared Gemini concurrency & sliding-window guard
│   │   └── main.py                        # FastAPI app & CORS configuration
│   ├── tests/
│   │   ├── test_api.py                    # Core API integration & regression suite
│   │   └── test_providers.py              # Mocked Gemini, safety, grounding & logging suite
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
│   │   │   ├── ProjectBrief.jsx
│   │   │   ├── RequestInput.jsx
│   │   │   ├── SummaryCards.jsx
│   │   │   └── UnclearRequirements.jsx
│   │   ├── hooks/
│   │   │   ├── useLocalStorageDraft.js    # Persistent browser draft state
│   │   │   └── useSessionProvider.js      # Session-scoped provider selection (defaults to mock)
│   │   ├── pages/
│   │   │   └── Workspace.jsx              # Main application workspace
│   │   ├── services/
│   │   │   └── api.js                     # Timeout-aware API client & response validator
│   │   ├── utils/
│   │   │   ├── formatters.js              # Copy/export formatters & example requests
│   │   │   └── providerSelection.js       # Provider option metadata & session helpers
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── tests/
│   │   └── providerSelection.test.mjs     # Node.js unit tests for provider selection
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md
```

---

## Technology Stack

| Layer | Technologies Used (Verified in `package.json` & `requirements.txt`) |
| :--- | :--- |
| **Frontend** | React (`^19.0.0`), Vite (`^6.1.0`), JavaScript (ES Modules), Tailwind CSS (`^4.0.0` + `@tailwindcss/vite`), Lucide React (`^0.475.0`), HTML5, CSS3 |
| **Backend** | Python, FastAPI (`>=0.115.0`), Uvicorn (`>=0.32.0`), Pydantic (`>=2.10.0`), python-dotenv (`>=1.0.1`), HTTPX (`>=0.28.0`) |
| **AI & Analysis** | Google Gemini API via official `google-genai` (`==3.9.0`) SDK, Deterministic Mock Analysis Engine |
| **Quality & Validation** | Pytest (`>=8.3.0`), Node.js built-in test runner (`node --test`), Shared Evidence-Grounding Validator |
| **Deployment** | GitHub, Vercel (Frontend), Render (Backend) |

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

### `POST /api/analyze`
Analyzes a client project request using the explicitly selected provider (`mock` or `gemini`). If `provider` is omitted by older clients, the backend defaults to **`mock`**.

**Request body (Mock):**
```json
{
  "request_text": "Build a restaurant website with a homepage, menu page, online booking and contact form.",
  "provider": "mock"
}
```

**Request body (Gemini):**
```json
{
  "request_text": "Build a restaurant website with a homepage, menu page, online booking and contact form.",
  "provider": "gemini"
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

| Setting | Value |
| :--- | :--- |
| **Production URL** | https://brief-ready-coral-one.vercel.app |
| **Platform** | Vercel |
| **Root Directory** | `frontend` |
| **Build Command** | `npm run build` |
| **Output Directory** | `dist` |

**Vercel Environment Variables:**
```env
VITE_API_BASE_URL=https://briefready-api-q81q.onrender.com
VITE_API_TIMEOUT_MS=50000
VITE_MAX_REQUEST_LENGTH=5000
```

> **Security rule:** Keep `GEMINI_API_KEY` exclusively on the Render backend. Never add `GEMINI_API_KEY` or any API secret to Vercel frontend environment variables.

### Backend — Render

| Setting | Value |
| :--- | :--- |
| **Production URL** | https://briefready-api-q81q.onrender.com |
| **Platform** | Render |
| **Root Directory** | `backend` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |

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

## Round 1 vs Round 2 — What Changed?

In Round 1, BriefReady was submitted strictly as a proposal-only development plan describing the problem, target users, planned workflow, proposed React and FastAPI architecture, and future validation strategy—explicitly stating that development, research, and testing were not claimed as completed. In Round 2, that proposal was implemented, verified, hardened, and deployed as a publicly accessible web application.

| Area | Round 1 Proposal (Baseline PDF) | Round 2 Actual Implementation | Technical Decisions & Improvements |
| :--- | :--- | :--- | :--- |
| **AI Integration** | Planned one server-selected LLM provider (OpenAI or Gemini as candidates) via environment variable. | Supports two user-selectable providers per request: **Mock Analysis** (default) and **Google Gemini** (`google-genai==3.9.0`). | Added a frontend + API `provider` selector so users can demo deterministically without consuming quota or run live Gemini analysis. OpenAI is not a supported production provider (evaluated mid-development and removed so the app ships cleanly with Mock + Gemini). |
| **Backend Architecture** | Planned FastAPI validation, prompt construction, JSON parsing, and Pydantic checks. | Modular FastAPI app with `ProviderFactory`, `BaseAnalysisProvider`, `MockAnalysisProvider`, `GeminiAnalysisProvider`, `AnalysisService`, `AnalysisDraft`, and `GeminiTrafficGuard`. | Isolated provider adapters behind an ID-free `AnalysisDraft` contract so validation and response mapping are never duplicated per provider. |
| **Frontend Workspace** | Planned React + Vite + Tailwind CSS page for pasting requests, viewing 3-way classification, editing brief/checklist, and copying questions. | Full React 19 + Vite 6 + Tailwind v4 workspace with official logo/favicon (`frontend/public/briefready-logo.webp.png`), provider selector, 3 example requests, 9-field brief editor, checklist CRUD + progress bar, prioritized questions, and copy actions. | Added `sessionStorage` provider persistence (resetting new sessions to `mock`), `localStorage` draft persistence, and copy helpers guaranteed to read the latest edited state. |
| **Evidence Grounding** | Planned exact-quote verification, downgrading unsupported claims, and marking gaps `"To be confirmed"`. | Dedicated `grounding_validator.py` running after every provider: exact substring checks, vague-term separation, ungrounded tech/budget/date/goal sanitization, missing-info deduplication, and sequential backend IDs. | Prevents model-invented IDs, prevents subjective adjectives (`modern`, `quickly`) from entering Confirmed requirements, and merges overlapping missing-info categories (`Design references and UX expectations`). |
| **Deployment** | Planned Vercel frontend + Render backend deployment in Phase E. | Publicly deployed on Vercel (`https://brief-ready-coral-one.vercel.app`) and Render (`https://briefready-api-q81q.onrender.com`) with CORS and secret-free `/api/health`. | Health endpoint exposes per-provider availability (`mock` always available, `gemini` configured/unavailable) while keeping API status independent of Gemini errors. |
| **Reliability & Safety** | Planned input checks, one JSON repair retry, safe errors, basic rate limiting, and metadata-only logging. | Implemented strict `422`/`429`/`502`/`503` mapping, no silent Mock fallback on Gemini failure, `GeminiTrafficGuard` (concurrency + sliding-window rate limit), bounded `503` retry (`HttpRetryOptions`), and secret-redacting JSON logs. | Never retries `429` quota errors; preserves user input on failure; redacts API keys, headers, and tokens across all structured logs and client error messages. |
| **Validation & Research** | Round 1 outlined *planned* interviews, surveys, and manual test cases—not completed findings. | Implemented automated Pytest (`24/24`) and Node (`3/3`) test suites, local + production Gemini integration tests, and Stage 3.1 manual QA (`8/8`). | Kept scope honest: Round 1 interviews and surveys remain unconducted and are not claimed as completed research; verification relies on automated software tests and manual product QA. |

---

## Testing and Verification Results

> **Verification scope:** Automated tests use mocked Gemini SDK clients so no live API quota is spent during test runs. Live Gemini integration and manual QA results below are reported separately from automated tests.

### Automated Tests & Production Build

| Check | Result | Notes |
| :--- | :--- | :--- |
| **Backend Automated Tests (`pytest`)** | **24 / 24 passed** | Covers core API regressions, provider selection, omitted-provider default (`mock`), invalid-provider rejection (`422`), mocked Gemini parsing/error/quota paths, shared grounding validation, rate limiting, and secret redaction. |
| **Frontend Provider Selection Tests (`node --test`)** | **3 / 3 passed** | Verifies new sessions default to `mock`, only `mock` and `gemini` are exposed, session switching works, and invalid values fall back to `mock`. |
| **Frontend Production Build (`npm run build`)** | **Passed** | Vite compiled the React + Tailwind production bundle cleanly into `frontend/dist/`. |

### Live Integration & Manual Production QA

- **Local Gemini Integration:** A real Gemini analysis was successfully completed using `gemini-3.1-flash-lite`.
- **Production Mock Analysis:** Successfully tested using the publicly deployed Vercel frontend and Render backend.
- **Production Gemini Analysis:** Successfully tested through the deployed website.
- **Stage 3.1 Manual Production QA — 8 / 8 checks passed:**
  1. Public website works on desktop and mobile.
  2. Mock is selected by default in a fresh session.
  3. Switching from Mock to Gemini works.
  4. Switching from Gemini to Mock works.
  5. Gemini errors are handled without Mock fallback.
  6. Original requests and edits persist correctly after refresh.
  7. API connectivity remains accurate when Gemini is unavailable.
  8. No secrets or development-stage labels appear publicly.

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

## Future Roadmap — Round 3

The following enhancements are planned for future development and are **not implemented** in the current product:

### 1. Smart Scope-Change Detection
Compare updated client messages against an earlier project request or brief version to automatically highlight newly added, modified, or removed requirements before teams absorb hidden scope creep.

### 2. Multilingual Requirement Analysis
Accept client requests written in multiple languages and generate structured, evidence-grounded project briefs and client questions for international freelancers and distributed teams.

### 3. Project-Specific Brief Templates
Introduce tailored brief schemas, missing-information checks, and clarification question packs specialized for:
- Website development
- Mobile applications
- E-Commerce platforms
- AI/ML projects
