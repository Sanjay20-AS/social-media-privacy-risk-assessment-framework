# Social Media Privacy Risk Assessment Framework

A defensive, educational cybersecurity self-assessment web application that helps users evaluate their personal social media privacy posture through a structured 20-indicator questionnaire, deterministic risk scoring, prioritized recommendations, an interactive dark-themed dashboard, downloadable PDF/JSON reports, and synthetic demonstration analytics.

> **Privacy & Security Notice:** This project does not perform social media scraping, account enumeration, private profile access, or platform privacy-control bypassing. It does not collect actual passwords, login credentials, email addresses, phone numbers, or social-media handles. Users provide categorical answers (`Yes`, `No`, or `Not Sure`) to educational assessment questions.

---

## 1. Project Objectives

- Provide an accessible, non-invasive self-assessment of common social media privacy and security risks.
- Normalize categorical responses into eight structured privacy categories.
- Calculate deterministic, transparent risk scores (0–100) and risk classifications (`LOW`, `MODERATE`, `HIGH`, `CRITICAL`).
- Generate actionable, beginner-friendly recommendations and an interactive improvement checklist.
- Export assessment reports in PDF and JSON formats.
- Demonstrate aggregate privacy analytics using fixed synthetic demonstration data without exposing actual assessment records.

---

## 2. Technology Stack

### Frontend
- **React 18**
- **TypeScript**
- **Vite 5**
- **npm**
- **Vitest** and **React Testing Library**

### Backend
- **Python 3.11+**
- **FastAPI**
- **Uvicorn**
- **Pydantic v2** and **Pydantic Settings**
- **SQLAlchemy 2.x**
- **ReportLab 5.x**
- **Pytest** and **HTTPX**

### Database
- **SQLite**, accessed through SQLAlchemy ORM.
- Default database: `data/privacy_framework.db`.

---

## 3. Architecture Overview

The application uses a modular client-server architecture.

- **Frontend (`frontend/`):** A React + TypeScript single-page application providing the questionnaire, dashboard, risk visualization, recommendations, interactive checklist, report downloads, and synthetic analytics.
- **Backend (`backend/`):** A FastAPI REST API providing questionnaire data, validation, assessment persistence, normalization, risk scoring, recommendations, report generation, and synthetic analytics.
- **Database:** SQLite stores submitted assessment records through SQLAlchemy ORM.

The frontend communicates with the backend through HTTP requests using JSON for application data and downloadable responses for reports.

---

## 4. Project Directory Structure

```text
social-media-privacy-risk-assessment-framework/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── analytics.py
│   │   │   ├── assessments.py
│   │   │   └── health.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── questionnaire.py
│   │   │   └── scoring_config.py
│   │   ├── database/
│   │   │   └── session.py
│   │   ├── models/
│   │   │   └── assessment.py
│   │   ├── schemas/
│   │   │   └── assessment.py
│   │   ├── services/
│   │   │   ├── analytics_service.py
│   │   │   ├── assessment_service.py
│   │   │   ├── normalization_service.py
│   │   │   ├── recommendation_service.py
│   │   │   ├── report_service.py
│   │   │   └── scoring_service.py
│   │   └── main.py
│   ├── tests/
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── types/
│   │   ├── App.tsx
│   │   ├── index.css
│   │   └── main.tsx
│   ├── public/
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── data/                         # Local SQLite database (gitignored)
├── docs/
│   └── PROJECT_DOCUMENTATION.md
├── .gitignore
└── README.md
```

The directory structure above summarizes the principal project files and modules. Additional test, configuration, and supporting files may also exist.

---

## 5. Prerequisites

- Python 3.11 or newer
- Node.js 20+ and npm
- Git

---

## 6. Installation and Environment Configuration

### Backend Installation (Windows PowerShell)

Run these commands from the project root:

```powershell
# Create a Python virtual environment
python -m venv backend\.venv

# Activate the environment
.\backend\.venv\Scripts\Activate.ps1

# Install backend dependencies
pip install -r backend\requirements.txt
```

### Frontend Installation

```powershell
cd frontend
npm install
```

### Environment Configuration

Copy the example environment files if you want to customize local settings:

```powershell
# From the project root
Copy-Item backend\.env.example backend\.env
Copy-Item frontend\.env.example frontend\.env
```

Configuration:

- `backend/.env`: Application name, environment, debug settings, database URL, and CORS origins.
- `frontend/.env`: `VITE_API_BASE_URL`, which defaults to `http://127.0.0.1:8000`.

Do not commit actual environment files containing private configuration.

---

## 7. SQLite Database Setup

The backend uses SQLite through SQLAlchemy ORM.

- The default database location is `data/privacy_framework.db`.
- The database directory is created automatically when required by the backend.
- The `assessments` table is initialized by the application.
- Assessment records contain a UUID, creation timestamp, and submitted categorical responses.
- Local database files are excluded from Git through `.gitignore`.

No separate database server is required.

---

## 8. Running the Application

Open two PowerShell terminals from the project root.

### Terminal 1 — Backend (FastAPI)

```powershell
cd backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend API:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### Terminal 2 — Frontend (Vite)

```powershell
cd frontend
npm run dev
```

Open the application:

`http://localhost:5173`

---

## 9. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Checks API and SQLite connectivity |
| GET | `/api/questionnaire` | Returns four sections and 20 indicators |
| POST | `/api/assessments` | Validates and creates an assessment |
| GET | `/api/assessments/{assessment_id}` | Retrieves an assessment |
| DELETE | `/api/assessments/{assessment_id}` | Permanently deletes an assessment |
| POST | `/api/assessments/{assessment_id}/normalize` | Normalizes assessment responses |
| POST | `/api/assessments/{assessment_id}/score` | Calculates category and overall risk scores |
| POST | `/api/assessments/{assessment_id}/recommendations` | Generates recommendations and checklist |
| GET | `/api/assessments/{assessment_id}/report/pdf` | Generates a downloadable PDF report |
| GET | `/api/assessments/{assessment_id}/report/json` | Generates a downloadable JSON report |
| GET | `/api/analytics/synthetic` | Returns synthetic demonstration analytics |

Unknown assessment IDs return `404 Not Found` for assessment-specific operations. Successful deletion returns `204 No Content`.

---

## 10. Questionnaire and Privacy Categories

The questionnaire contains 20 indicators organized into four sections.

The indicators cover:

1. Profile visibility
2. Personal-information exposure
3. Contact-information exposure
4. Location exposure
5. Workplace and education exposure
6. Birthday exposure
7. Family and relationship information
8. Post visibility
9. Friend and follower controls
10. Tagging permissions
11. Third-party application access
12. Account authentication
13. Multi-factor authentication
14. Password reuse awareness
15. Login alerts
16. Unknown connection requests
17. Suspicious links and messages
18. Photo metadata awareness
19. Historical posts
20. Social-engineering exposure

All questions accept `Yes`, `No`, or `Not Sure`.

Client-side and server-side validation prevent incomplete or invalid submissions.

---

## 11. Response Normalization

The normalization service converts submitted answers into standardized values:

| Questionnaire answer | Normalized value |
|---|---|
| Yes | `yes` |
| No | `no` |
| Not Sure | `unknown` |

The 20 indicators are grouped into eight categories:

| Category | Questions | Weight |
|---|---|---:|
| Profile Visibility | q1, q8 | 10% |
| Personal Information Exposure | q2, q5, q6, q7 | 15% |
| Contact & Location Exposure | q3, q4, q18 | 15% |
| Social Interaction Controls | q9, q10, q16 | 10% |
| Third-Party Access | q11 | 10% |
| Authentication Security | q12, q13, q14 | 20% |
| Suspicious Activity Awareness | q15, q17, q20 | 10% |
| Historical Content Exposure | q19 | 10% |
| **Total** | **q1–q20** | **100%** |

Normalization does not modify the stored assessment.

---

## 12. Risk Scoring Methodology

The scoring engine uses deterministic indicator points:

- Risk-increasing response: `5.0` points.
- Protective response: `0.0` points.
- Unknown (`Not Sure`) response: `2.5` points.

### Category score

Each category score is calculated using:

```text
Category Score =
(Awarded Risk Points / Maximum Possible Category Points) × 100
```

### Overall score

The overall score is the weighted average of the eight category scores.

```text
Overall Score =
Sum(Category Score × Category Weight) / 100
```

The final overall score is rounded to the nearest integer using half-up rounding.

### Risk classification

| Score | Classification |
|---|---|
| 0–20 | LOW |
| 21–40 | MODERATE |
| 41–70 | HIGH |
| 71–100 | CRITICAL |

These weights, scoring rules, and classifications are project-defined educational heuristics. They are not scientifically validated probabilities of account compromise.

---

## 13. Recommendation Engine

The recommendation engine generates deterministic, actionable guidance based on normalized responses and category weights.

- Risk-increasing responses generate corrective recommendations.
- Unknown responses generate verification-focused guidance with indicator-specific actions.
- Protective responses do not generate corrective recommendations.

Recommendation priorities:

| Priority | Prioritization rule |
|---|---|
| Critical | Category weight of 20 |
| High | Category weight of 15 |
| Medium | Category weight of 10 |
| Low | Unknown responses requiring verification |

Each recommendation includes an identifier, question reference, category, title, explanation, priority, actions, and checklist reference.

The recommendations are educational guidance and do not confirm that an account has been compromised.

---

## 14. React Dashboard

The frontend provides a dark cybersecurity-themed interface with five primary views:

- **Dashboard:** Overall risk score, risk classification, and category risk analysis.
- **New Assessment:** Questionnaire, section navigation, validation, and submission.
- **Recommendations:** Prioritized recommendations and corrective actions.
- **Privacy Checklist:** Interactive checklist and completion progress.
- **Synthetic Analytics:** Aggregate synthetic demonstration statistics.

The dashboard visualizes all eight category scores and presents the assessment results in an accessible format.

Checklist completion is stored in frontend memory only. It is not persisted in SQLite and does not change the assessment score.

---

## 15. PDF and JSON Reports

The application provides two assessment export formats.

### PDF report

Generated using ReportLab, the PDF includes:

- Assessment identifier and timestamps.
- Overall risk score and classification.
- Eight category scores and weights.
- Identified weaknesses and uncertainties.
- Prioritized recommendations and actions.
- Privacy improvement checklist.
- Scoring methodology and educational disclaimer.

### JSON report

Provides a structured machine-readable representation of assessment metadata, responses, normalized results, scores, recommendations, checklist information, methodology, and disclaimer.

Both reports are generated on demand without modifying the stored assessment.

Checklist completion is explicitly represented as:

`Not tracked in this report`

Reports are returned to the frontend for browser-based download. The application does not require a server-side reports archive.

---

## 16. Synthetic Aggregate Analytics

The synthetic analytics feature uses a fixed, deterministic demonstration dataset.

| Metric | Synthetic value |
|---|---:|
| Simulated assessments | 120 |
| Average risk score | 43.5 / 100 |
| LOW | 24 |
| MODERATE | 42 |
| HIGH | 39 |
| CRITICAL | 15 |

The analytics dashboard also displays:

- Eight category average risk scores.
- Common simulated privacy weaknesses.
- Risk-level distribution.

> **Synthetic Data Notice:** These figures are synthetic demonstration data. They do not represent actual users, actual assessments, or real-world aggregate privacy statistics. The analytics service does not query SQLite assessment records.

---

## 17. Assessment Deletion

Users can permanently delete their submitted assessment.

- The frontend provides a deletion confirmation.
- The backend deletes the corresponding SQLite record.
- Successful deletion returns `204 No Content`.
- Unknown assessment IDs return `404 Not Found`.
- The frontend clears the deleted assessment's results and related state.
- A deleted assessment cannot be retrieved through the assessment retrieval endpoint.

Deletion is permanent.

---

## 18. Testing and Verification

### Backend tests

```powershell
backend\.venv\Scripts\pytest.exe backend\tests -v
```

Latest verified result:

`64 passed, 1 warning`

The warning is an existing Starlette/HTTPX deprecation warning.

### Python dependency verification

```powershell
backend\.venv\Scripts\python.exe -m pip check
```

Latest verified result:

`No broken requirements found.`

### Frontend tests

```powershell
npm --prefix frontend test
```

Latest verified result:

- 2 test files passed.
- 14 tests passed.

### TypeScript check and production build

```powershell
npm --prefix frontend run build
```

Latest verified result:

- TypeScript compilation passed.
- Vite production build passed.

### Manual application verification

The following browser workflows were also manually tested:

- Landing page and browser console.
- Questionnaire display and section validation.
- Assessment submission and risk scoring.
- Recommendation display.
- Checklist interaction.
- PDF and JSON downloads.
- Synthetic analytics display.
- Assessment deletion.
- Backend `404` verification after deletion.

---

## 19. Security and Privacy Limitations

The application is designed as a defensive educational tool, but it has important limitations.

### No authentication or multi-user ownership

The current local application does not implement user authentication or assessment ownership controls.

Anyone who can access the API and obtain an assessment ID may retrieve or delete that assessment.

Assessment IDs are not an authorization mechanism.

### Self-reported educational results

The framework relies on user-provided answers. It does not inspect actual social-media account settings, verify account configurations, detect active compromises, or guarantee online safety.

### Checklist persistence

Checklist completion is stored in frontend memory and is not saved to the database.

### Dependency audit findings

The latest frontend dependency audit reported two existing development-dependency vulnerabilities:

- `esbuild` — moderate severity.
- `vite` — high severity.

These findings were not remediated during project completion. No major dependency upgrade was performed. Reassess the dependency tree before future development or release changes.

---

## 20. Future Enhancements

Potential future improvements include:

- Optional user authentication and per-user assessment ownership.
- Persistent checklist completion tracking.
- Assessment history and longitudinal risk comparisons.
- Additional educational privacy modules.
- Multi-language support.
- Expanded accessibility and usability testing.

These are potential future enhancements, not features claimed as currently implemented.

---

## 21. Educational Disclaimer

This framework is a self-reported educational cybersecurity assessment tool.

It does not:
- Access social-media accounts.
- Verify actual account privacy settings.
- Collect passwords or login credentials.
- Detect active account compromise.
- Calculate scientifically validated probabilities of compromise.
- Guarantee personal privacy or online safety.

The purpose of the application is to improve privacy awareness and encourage safer social-media practices.

---

## 22. Project Completion

All eight planned implementation phases have been completed:

1. Architecture and project initialization.
2. Privacy questionnaire and validation.
3. Privacy feature normalization.
4. Risk analysis and scoring engine.
5. Recommendation engine.
6. React dashboard and visualization.
7. Reports and synthetic analytics.
8. Final testing, security verification, documentation, and project completion.

**Final project assessment:** Approved with limitations.

The project is maintained as an educational cybersecurity framework with documented technical and security boundaries.