# Social Media Privacy Risk Assessment Framework

A defensive, educational self-assessment framework designed to help users evaluate their personal social media privacy posture.

> **Privacy & Security Notice:** This project does **not** perform social media scraping, account enumeration, private profile access, or platform privacy-control bypassing. It never collects real passwords, login credentials, or unnecessary personal identifiers.

---

## 1. Approved Technology Stack

### Frontend
- React 18
- TypeScript
- Vite
- npm

### Backend
- Python 3.11+
- FastAPI
- Uvicorn
- Pydantic & Pydantic Settings
- SQLAlchemy 2.x

### Database
- SQLite (via SQLAlchemy ORM)

---

## 2. High-Level Architecture

The project is separated into two independent layers:
- **`frontend/`**: A React + TypeScript + Vite single-page application that communicates with the backend over HTTP/JSON.
- **`backend/`**: A FastAPI REST API that handles configuration, health checks, and SQLite database session management via SQLAlchemy 2.x.

---

## 3. Project Directory Structure

```text
social-media-privacy-risk-assessment-framework/
├── backend/
│   ├── app/
│   │   ├── api/          # API route handlers (health check)
│   │   ├── core/         # Application settings and environment loading
│   │   ├── database/     # SQLAlchemy engine, Base, session management
│   │   ├── models/       # ORM models (reserved for future phases)
│   │   ├── schemas/      # Pydantic schemas (reserved for future phases)
│   │   ├── services/     # Business logic (reserved for future phases)
│   │   └── main.py       # FastAPI entry point and CORS configuration
│   ├── tests/            # Backend tests
│   ├── .env.example      # Example backend environment variables
│   └── requirements.txt  # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/   # Reusable UI components
│   │   ├── pages/        # Page views (LandingPage)
│   │   ├── services/     # API client (apiService)
│   │   ├── types/        # TypeScript interfaces
│   │   ├── App.tsx       # Root React component
│   │   └── main.tsx      # Frontend entry point
│   ├── public/           # Static assets
│   ├── .env.example      # Example frontend environment variables
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── data/                 # Local SQLite database directory (gitignored)
├── reports/              # Generated reports directory (gitignored)
├── docs/                 # Project documentation
├── .gitignore
└── README.md
```

---

## 4. Prerequisites

- **Python 3.11 or newer**
- **Node.js 20+ and npm**
- **Git**

---

## 5. Backend Installation

From the project root directory:

```powershell
# 1. Create a Python virtual environment
python -m venv backend\.venv

# 2. Activate the virtual environment (Windows PowerShell)
.\backend\.venv\Scripts\Activate.ps1

# 3. Install Python dependencies
pip install -r backend\requirements.txt
```

---

## 6. Frontend Installation

From the project root directory:

```powershell
cd frontend
npm install
```

---

## 7. Environment Configuration

Copy the example environment files if you want to customize local settings (safe development defaults are already provided):

```powershell
# Backend
Copy-Item backend\.env.example backend\.env

# Frontend
Copy-Item frontend\.env.example frontend\.env
```

- `backend/.env`: Configures `APP_NAME`, `ENVIRONMENT`, `DATABASE_URL`, and `CORS_ORIGINS`.
- `frontend/.env`: Configures `VITE_API_BASE_URL` (defaults to `http://127.0.0.1:8000`).

---

## 8. SQLite Database Setup

SQLite is configured via `DATABASE_URL` in `backend/.env` (defaulting to `data/privacy_framework.db` in the project root).

- The `data/` directory is created automatically when the backend starts.
- Local `.db` / `.sqlite` files are excluded from Git via `.gitignore`.
- No domain tables are created in Phase 1.

---

## 9. Running the Application

Open two terminals:

### Terminal 1 — Start the Backend (FastAPI)

```powershell
cd backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload --host 127.0.0.1 --port 8000
```

### Terminal 2 — Start the Frontend (Vite)

```powershell
cd frontend
npm run dev
```

Then open `http://localhost:5173` in your browser.

---

## 10. Health-Check Endpoint

- **URL:** `GET http://127.0.0.1:8000/api/health`
- **Purpose:** Confirms that the FastAPI server is running and that SQLite database connectivity (`SELECT 1`) succeeds.
- **Example Response:**
  ```json
  {
    "status": "ok",
    "service": "Social Media Privacy Risk Assessment Framework",
    "environment": "development",
    "database": "connected"
  }
  ```

---

## 11. Current Scope (Phase 1 & Phase 2) & Future Features

### Implemented in Phase 1 & Phase 2
- Modular `frontend/` and `backend/` project structure
- FastAPI application entry point, configuration, and CORS setup
- SQLAlchemy 2.x + SQLite database engine, `Base`, and managed `get_db` session dependency
- `GET /api/health` endpoint with database connectivity verification
- **Phase 2:** Authoritative 20-indicator privacy self-assessment questionnaire (`GET /api/questionnaire`) organized into 4 sections (Profile & personal information, Content & audience controls, Account security awareness, Content & social exposure)
- **Phase 2:** Strict server-side & client-side validation (`POST /api/assessments`) and SQLite persistence (`assessments` table)
- **Phase 2:** Assessment retrieval endpoint (`GET /api/assessments/{assessment_id}`)
- **Phase 2:** Permanent assessment deletion endpoint (`DELETE /api/assessments/{assessment_id}`): returns `204 No Content` on success or `404 Not Found` for an unknown assessment ID. Deletion is permanent.
- **Phase 2:** Accessible React questionnaire UI with section navigation, progress bar, review screen, submission confirmation, and permanent deletion confirmation
- **Phase 2:** Automated Pytest backend suite and Vitest frontend suite
- **Phase 3:** Privacy feature normalization (`POST /api/assessments/{assessment_id}/normalize`) converting `Yes`/`No`/`Not Sure` to `yes`/`no`/`unknown` and grouping `q1`–`q20` into eight categories (`profile_visibility`, `personal_information_exposure`, `contact_location_exposure`, `social_interaction_controls`, `third_party_access`, `authentication_security`, `suspicious_activity_awareness`, `historical_content_exposure`). Normalization does not calculate risk scores or modify stored records.
- **Phase 4:** Risk analysis and scoring engine (`POST /api/assessments/{assessment_id}/score`). Each indicator is scored `5` (risk-increasing), `0` (protective), or `2.5` (`unknown` / Not Sure). Category scores (0–100) are weighted (`profile_visibility`: 10, `personal_information_exposure`: 15, `contact_location_exposure`: 15, `social_interaction_controls`: 10, `third_party_access`: 10, `authentication_security`: 20, `suspicious_activity_awareness`: 10, `historical_content_exposure`: 10; total 100) into a rounded integer overall score classified as `LOW` (0–20), `MODERATE` (21–40), `HIGH` (41–70), or `CRITICAL` (71–100). These are project-defined educational weights, not clinically or scientifically validated probabilities of compromise.
- **Phase 5:** Deterministic recommendation engine (`POST /api/assessments/{assessment_id}/recommendations`). Generates prioritized, beginner-friendly corrective recommendations (`Critical`, `High`, `Medium`, `Low`) and a corresponding improvement checklist without modifying stored assessments or persisting checklist state. Recommendation priorities are deterministic category-weight-based prioritization heuristics, not independent predictions of compromise probability, and recommendations are educational guidance rather than confirmation of account compromise.
- **Phase 6:** Dark cybersecurity-themed React dashboard (`Dashboard`, `New Assessment`, `Recommendations`, `Privacy Checklist`) with 8-category visualization and in-memory checklist progress.
- **Phase 7:** Downloadable PDF (`GET /api/assessments/{assessment_id}/report/pdf` via ReportLab) and JSON (`GET /api/assessments/{assessment_id}/report/json`) assessment reports, plus deterministic synthetic demonstration analytics (`GET /api/analytics/synthetic`). Synthetic analytics use fixed demonstration data and never query real SQLite assessment records.

> **Disclaimer:** This is a self-reported educational assessment, not a guarantee of account compromise or safety. This local educational application has no authentication or multi-user ownership controls; anyone with an assessment ID who can access the API can retrieve or delete that assessment.

### Testing Commands

```powershell
# Backend tests (Pytest)
backend\.venv\Scripts\pytest.exe backend\tests -v

# Frontend tests (Vitest)
npm --prefix frontend test
```

### Not Yet Implemented (Planned for Later Phases)
- Risk scoring algorithms & risk classification
- Recommendation engine
- Full React dashboard & assessment history
- PDF or JSON report generation
- User authentication (if applicable)
