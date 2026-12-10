# BriefReady — Stage 1 Foundation

**Team:** PromptForge  
**Developer:** Mohammad Najre Alam  
**Event:** TryHackingMe Hackathon  

BriefReady transforms vague, unstructured client project requests into structured, editable project briefs by separating **Confirmed Requirements**, **Unclear Requirements**, and **Missing Information**.

> **Stage 1 Notice:** This repository contains the Stage 1 frontend and backend foundation. Project analysis currently uses an isolated temporary mock analysis service (`backend/app/services/mock_analysis.py`) for integration testing. Live AI/LLM analysis will be integrated in Stage 2.

## Project Structure

```text
BriefReady/
├── backend/
│   ├── app/
│   │   ├── api/routes.py
│   │   ├── core/config.py
│   │   ├── schemas/
│   │   │   ├── request.py
│   │   │   └── response.py
│   │   ├── services/
│   │   │   ├── analysis_service.py
│   │   │   └── mock_analysis.py
│   │   └── main.py
│   ├── tests/test_api.py
│   ├── .env.example
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── components/
    │   ├── hooks/
    │   ├── pages/Workspace.jsx
    │   ├── services/api.js
    │   └── utils/formatters.js
    ├── .env.example
    └── package.json
```

## Quick Start

### Backend
```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```
