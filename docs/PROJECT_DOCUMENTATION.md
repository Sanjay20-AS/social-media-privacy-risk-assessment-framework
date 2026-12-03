# Social Media Privacy Risk Assessment Framework
# Technical Documentation

## 1. Introduction and Project Purpose

The **Social Media Privacy Risk Assessment Framework** is a defensive, educational cybersecurity web application designed to help users evaluate their personal social media privacy posture.

The application uses a structured 20-indicator questionnaire to collect categorical self-reported answers, normalize responses into eight privacy categories, calculate deterministic risk scores, and generate prioritized recommendations.

It also provides:
- An interactive React dashboard.
- Category-level risk visualization.
- A privacy improvement checklist.
- PDF and JSON assessment reports.
- Synthetic aggregate analytics.

The framework is designed to promote privacy awareness without accessing or inspecting actual social-media accounts.

---

## 2. Problem Statement

Social media users frequently share personal information without fully understanding how their profile visibility, contact details, location information, third-party application permissions, and online interactions may expose them to privacy and security risks.

Traditional automated assessment approaches may require access to accounts, credentials, or external platform data.

Such approaches can introduce privacy concerns and unauthorized access risks.

This project addresses the problem through a non-invasive, self-reported educational assessment framework.

Users voluntarily answer categorical questions, and the application evaluates their responses using transparent, deterministic rules.

The system does not scrape social-media platforms, enumerate accounts, access private profiles, or bypass platform privacy controls.

---

## 3. Project Objectives

The primary objectives are:

1. Develop a structured 20-indicator privacy self-assessment questionnaire.
2. Provide strict frontend and backend input validation.
3. Store assessment responses locally using SQLite.
4. Normalize responses into eight standardized privacy categories.
5. Calculate weighted risk scores between 0 and 100.
6. Classify assessments into four risk levels.
7. Generate prioritized and actionable privacy recommendations.
8. Provide an interactive privacy improvement checklist.
9. Visualize assessment results through a responsive React dashboard.
10. Generate downloadable PDF and JSON reports.
11. Demonstrate aggregate privacy analytics using fixed synthetic data.
12. Provide assessment deletion functionality.

---

## 4. Functional Requirements

| ID | Requirement |
|---|---|
| FR-01 | Provide an authoritative 20-indicator questionnaire organized into four sections. |
| FR-02 | Validate all submitted answers on both frontend and backend. |
| FR-03 | Accept only the supported categorical answer values. |
| FR-04 | Store completed assessments in SQLite. |
| FR-05 | Retrieve and permanently delete assessment records. |
| FR-06 | Normalize responses into eight privacy categories. |
| FR-07 | Calculate category and overall risk scores. |
| FR-08 | Classify overall scores into four risk levels. |
| FR-09 | Generate prioritized recommendations and checklist items. |
| FR-10 | Display assessment results through a React dashboard. |
| FR-11 | Generate PDF and JSON reports. |
| FR-12 | Provide explicitly labelled synthetic aggregate analytics. |

---

## 5. Non-Functional Requirements

### Privacy and Security

- No social-media scraping or account enumeration.
- No collection of actual passwords or login credentials.
- No private profile access or privacy-control bypassing.
- Strict request validation.
- Local SQLite persistence.
- Environment files and database files excluded from Git.
- Dynamic text escaped when inserted into ReportLab paragraph markup.

### Determinism

Identical assessment inputs must produce consistent normalized responses, risk scores, and recommendations.

### Maintainability

The frontend and backend are separated into modular directories, with dedicated components, API routes, schemas, and business logic services.

### Usability

The interface provides responsive layouts, questionnaire validation, loading and error states, risk visualizations, and interactive checklist controls.

---

## 6. System Architecture

The application follows a two-tier client-server architecture.

### Frontend

**Technology:** React 18, TypeScript, Vite.

Responsibilities:
- Display the questionnaire.
- Validate user input.
- Submit assessment responses.
- Retrieve scoring and recommendation results.
- Display the dashboard.
- Manage checklist interactions.
- Download PDF and JSON reports.
- Display synthetic analytics.

### Backend

**Technology:** Python 3.11+, FastAPI, SQLAlchemy 2.x.

Responsibilities:
- Serve questionnaire data.
- Validate submitted assessment responses.
- Store and retrieve assessment records.
- Normalize assessment responses.
- Calculate risk scores.
- Generate recommendations.
- Generate assessment reports.
- Serve synthetic aggregate analytics.

### Database

**Technology:** SQLite.

Responsibilities:
- Persist submitted assessment records.
- Support retrieval and permanent deletion.
- Maintain assessment metadata and categorical responses.

### Communication

The frontend communicates with the backend through HTTP API requests.

- JSON is used for questionnaire, assessment, scoring, recommendation, and analytics data.
- PDF and JSON report endpoints provide downloadable report responses.
- CORS is configured by the backend.

---

## 7. Frontend Architecture

The frontend is located in `frontend/`.

### Main application flow

```text
main.tsx
   |
   v
App.tsx
   |
   v
LandingPage.tsx
   |
   +--> Questionnaire
   |
   +--> Risk Overview
   |
   +--> Category Risk Chart
   |
   +--> Recommendation List
   |
   +--> Privacy Checklist
   |
   +--> Synthetic Analytics
   |
   +--> PDF / JSON Downloads
```

### Important frontend components

| Component | Responsibility |
|---|---|
| `Questionnaire.tsx` | Questionnaire sections, validation, submission, deletion |
| `RiskOverviewCard.tsx` | Overall risk score and classification |
| `CategoryRiskChart.tsx` | Eight-category risk visualization |
| `RecommendationList.tsx` | Prioritized recommendations |
| `PrivacyChecklist.tsx` | Interactive improvement checklist |
| `SyntheticAnalyticsPanel.tsx` | Synthetic aggregate analytics |
| `LandingPage.tsx` | Main dashboard navigation and application state |

### API client

`frontend/src/services/api.ts` provides the frontend API integration.

It communicates with the backend using the configured `VITE_API_BASE_URL`.

### State management

React hooks manage:
- Active dashboard view.
- Assessment identifier.
- Scoring results.
- Recommendation results.
- Checklist completion.
- Report download states.
- Synthetic analytics data.

The checklist is stored in frontend memory only.

The application also uses request-epoch protection to prevent stale asynchronous responses from restoring deleted assessment results.

---

## 8. Backend Architecture

The backend is located in `backend/`.

### Main application

`backend/app/main.py` initializes the FastAPI application.

Responsibilities include:
- Application configuration.
- CORS configuration.
- Database table initialization.
- API router registration.

### Core modules

| Module | Responsibility |
|---|---|
| `core/config.py` | Environment and application settings |
| `core/questionnaire.py` | Authoritative questionnaire definitions |
| `core/scoring_config.py` | Category weights, scoring rules, risk bands |

### Database module

`database/session.py` provides:
- SQLAlchemy engine.
- Declarative Base.
- Session factory.
- Database dependency.

### Model module

`models/assessment.py` defines the SQLAlchemy assessment model.

### Schema module

`schemas/assessment.py` defines request and response validation structures.

### API module

| File | Responsibility |
|---|---|
| `api/health.py` | Health-check endpoint |
| `api/assessments.py` | Assessment operations, normalization, scoring, recommendations, reports |
| `api/analytics.py` | Synthetic analytics endpoint |

### Service module

| Service | Responsibility |
|---|---|
| `assessment_service.py` | Assessment database operations |
| `normalization_service.py` | Response normalization |
| `scoring_service.py` | Risk calculations |
| `recommendation_service.py` | Recommendation generation |
| `report_service.py` | PDF and JSON report generation |
| `analytics_service.py` | Fixed synthetic analytics |

---

## 9. Database Design and Assessment Lifecycle

The application uses SQLite through SQLAlchemy ORM.

### Assessments table

The assessment model contains the following principal fields:

| Field | Description |
|---|---|
| `id` | UUID-based assessment identifier |
| `created_at` | Assessment creation timestamp |
| `responses` | JSON representation of the 20 categorical answers |

### Assessment lifecycle

```text
User completes questionnaire
          |
          v
Frontend validates responses
          |
          v
POST /api/assessments
          |
          v
Backend validates request
          |
          v
Assessment saved in SQLite
          |
          v
Assessment ID returned
          |
          v
Normalization / Scoring / Recommendations
          |
          v
Dashboard and report generation
          |
          v
User may permanently delete assessment
```

Normalization, scoring, recommendation, and report generation operate on the submitted assessment without changing its stored response data.

Deletion permanently removes the corresponding assessment record.

---

## 10. Questionnaire Design and 20 Indicators

The questionnaire is defined in `backend/app/core/questionnaire.py`.

It contains four sections and twenty privacy indicators.

### Section A — Profile and Personal Information

| Question | Indicator |
|---|---|
| Q1 | Profile visibility |
| Q2 | Personal-information exposure |
| Q3 | Contact-information exposure |
| Q4 | Location exposure |
| Q5 | Workplace and education exposure |
| Q6 | Birthday exposure |
| Q7 | Family and relationship information |

### Section B — Content and Audience Controls

| Question | Indicator |
|---|---|
| Q8 | Post visibility |
| Q9 | Friend and follower controls |
| Q10 | Tagging permissions |
| Q11 | Third-party application access |
| Q12 | Account authentication |

### Section C — Account Security Awareness

| Question | Indicator |
|---|---|
| Q13 | Multi-factor authentication |
| Q14 | Password reuse awareness |
| Q15 | Login alerts |
| Q16 | Unknown connection requests |
| Q17 | Suspicious links and messages |

### Section D — Content and Social Exposure

| Question | Indicator |
|---|---|
| Q18 | Photo metadata awareness |
| Q19 | Historical posts |
| Q20 | Social-engineering exposure |

### Supported answers

Each question accepts one of:

- `Yes`
- `No`
- `Not Sure`

Incomplete and invalid submissions are rejected.

The questionnaire does not request actual passwords, contact details, social-media handles, or other direct account identifiers.

---

## 11. Eight-Category Normalization Mapping

The normalization service is implemented in:

`backend/app/services/normalization_service.py`

### Answer conversion

| Original answer | Normalized value |
|---|---|
| Yes | `yes` |
| No | `no` |
| Not Sure | `unknown` |

### Category mapping

| Category | Question IDs | Weight |
|---|---|---:|
| `profile_visibility` | q1, q8 | 10 |
| `personal_information_exposure` | q2, q5, q6, q7 | 15 |
| `contact_location_exposure` | q3, q4, q18 | 15 |
| `social_interaction_controls` | q9, q10, q16 | 10 |
| `third_party_access` | q11 | 10 |
| `authentication_security` | q12, q13, q14 | 20 |
| `suspicious_activity_awareness` | q15, q17, q20 | 10 |
| `historical_content_exposure` | q19 | 10 |

The category mapping covers all twenty question identifiers exactly once.

Normalization is deterministic and does not modify stored assessment responses.

---

## 12. Risk Scoring Methodology

The scoring engine is implemented in:

- `backend/app/core/scoring_config.py`
- `backend/app/services/scoring_service.py`

### Indicator scoring

Each indicator has a maximum possible risk score of 5 points.

| Response classification | Risk points |
|---|---:|
| Risk-increasing | 5.0 |
| Protective | 0.0 |
| Unknown | 2.5 |

The configured risk-increasing answer is applied according to the questionnaire's indicator definitions.

### Category score calculation

```text
Category Score =
(Total Awarded Risk Points / Maximum Possible Category Points) × 100
```

Each category score is expressed on a 0–100 scale.

Category scores are rounded to two decimal places.

### Category weights

| Category | Weight |
|---|---:|
| Profile Visibility | 10 |
| Personal Information Exposure | 15 |
| Contact & Location Exposure | 15 |
| Social Interaction Controls | 10 |
| Third-Party Access | 10 |
| Authentication Security | 20 |
| Suspicious Activity Awareness | 10 |
| Historical Content Exposure | 10 |
| **Total** | **100** |

### Overall risk calculation

```text
Overall Score =
Sum(Category Score × Category Weight) / 100
```

The result is rounded to the nearest integer using `ROUND_HALF_UP`.

### Risk classifications

| Overall score | Risk classification |
|---|---|
| 0–20 | LOW |
| 21–40 | MODERATE |
| 41–70 | HIGH |
| 71–100 | CRITICAL |

The scoring engine validates normalized input categories, question identifiers, response values, and completeness before calculating results.

### Methodology limitations

The scoring weights and thresholds are project-defined educational heuristics.

They are not based on a scientifically validated probability model and do not predict the likelihood of account compromise.

---

## 13. Recommendation Generation and Priority Logic

The recommendation service is implemented in:

`backend/app/services/recommendation_service.py`

The service uses normalized responses and scoring results to generate deterministic privacy recommendations.

### Response handling

**Risk-increasing responses**

Generate corrective recommendations relevant to the associated indicator.

**Protective responses**

Do not generate corrective recommendations.

**Unknown responses**

Generate verification-focused guidance using indicator-specific unknown actions.

Unknown responses are not automatically treated as confirmed privacy exposures.

### Priority assignment

| Priority | Rule |
|---|---|
| Critical | Category weight of 20 |
| High | Category weight of 15 |
| Medium | Category weight of 10 |
| Low | Unknown responses requiring verification |

### Recommendation structure

Each recommendation contains:
- Stable recommendation identifier.
- Question identifier.
- Privacy category.
- Recommendation title.
- Explanation.
- Priority.
- Recommended actions.
- Checklist reference.

### Checklist consistency

The service generates checklist entries corresponding to recommendations.

The checklist is presented in the frontend and is not persisted in SQLite.

Recommendation generation is deterministic and does not modify stored assessment records.

---

## 14. Dashboard Components and State Management

The frontend dashboard provides an interactive overview of assessment results.

### Risk Overview Card

`RiskOverviewCard.tsx`

Displays:
- Overall risk score.
- Risk classification.
- Educational score explanation.

### Category Risk Chart

`CategoryRiskChart.tsx`

Displays eight category scores using CSS-based horizontal bar visualization.

### Recommendation List

`RecommendationList.tsx`

Displays:
- Recommendation title.
- Priority.
- Category and question reference.
- Explanation.
- Recommended actions.

### Privacy Checklist

`PrivacyChecklist.tsx`

Provides interactive checklist controls and completion progress.

Checklist state is maintained in frontend memory and is not persisted across a full application reset or refresh.

### Synthetic Analytics Panel

`SyntheticAnalyticsPanel.tsx`

Displays:
- Simulated assessment count.
- Simulated average risk score.
- Risk-level distribution.
- Category averages.
- Common privacy weaknesses.
- Synthetic-data disclaimer.

### Questionnaire

`Questionnaire.tsx`

Provides:
- Section navigation.
- Answer selection.
- Input validation.
- Progress tracking.
- Review and submission.
- Assessment deletion confirmation.

### Deletion state synchronization

The frontend clears the active assessment state after successful deletion.

Request-epoch protection prevents outdated asynchronous requests from repopulating deleted assessment results.

---

## 15. PDF and JSON Report Generation

Report generation is implemented in:

`backend/app/services/report_service.py`

### PDF report

The PDF generator uses ReportLab and `SimpleDocTemplate`.

The report includes:
1. Project title.
2. Assessment identifier.
3. Assessment creation timestamp.
4. Report generation timestamp.
5. Overall score and risk classification.
6. Eight category scores and weights.
7. Identified weaknesses and uncertainties.
8. Prioritized recommendations.
9. Recommended actions.
10. Privacy improvement checklist.
11. Scoring methodology.
12. Educational disclaimer.

Dynamic text is escaped with `xml.sax.saxutils.escape` before being inserted into ReportLab paragraph markup.

### JSON report

The JSON report provides structured data including:
- Assessment metadata.
- Original categorical responses.
- Normalized responses.
- Overall scoring results.
- Category scoring information.
- Weaknesses and uncertainties.
- Recommendations and actions.
- Checklist information.
- Methodology.
- Educational disclaimer.

### Checklist reporting limitation

Checklist completion is maintained only in frontend memory.

Therefore, the exported reports explicitly state:

`Not tracked in this report`

The report generator does not claim that recommendations have been completed.

### Report generation behavior

Reports are generated on demand.

The backend returns report content to the frontend, which initiates browser-based downloads.

Report generation does not modify the stored assessment.

---

## 16. Synthetic Analytics Design

Synthetic analytics are implemented in:

`backend/app/services/analytics_service.py`

The service returns a fixed, deterministic demonstration dataset.

### Simulated metrics

| Metric | Value |
|---|---:|
| Simulated assessments | 120 |
| Average risk score | 43.5 |
| LOW | 24 |
| MODERATE | 42 |
| HIGH | 39 |
| CRITICAL | 15 |

### Risk distribution

| Risk level | Count | Percentage |
|---|---:|---:|
| LOW | 24 | 20% |
| MODERATE | 42 | 35% |
| HIGH | 39 | 33% |
| CRITICAL | 15 | 13% |

### Category averages

The service also supplies eight simulated category average scores and five common privacy weaknesses.

### Data isolation

Synthetic analytics:
- Do not query SQLite assessment records.
- Do not aggregate actual user responses.
- Do not expose real assessment identifiers.
- Return fixed demonstration data.

The dashboard clearly displays:

`Synthetic Demonstration Data`

The accompanying disclaimer states that the figures do not represent actual user assessments.

---

## 17. API Endpoint Reference

All application API routes use the `/api` prefix.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health and database connectivity |
| GET | `/api/questionnaire` | Retrieve questionnaire |
| POST | `/api/assessments` | Create an assessment |
| GET | `/api/assessments/{assessment_id}` | Retrieve an assessment |
| DELETE | `/api/assessments/{assessment_id}` | Permanently delete an assessment |
| POST | `/api/assessments/{assessment_id}/normalize` | Normalize responses |
| POST | `/api/assessments/{assessment_id}/score` | Calculate risk scores |
| POST | `/api/assessments/{assessment_id}/recommendations` | Generate recommendations |
| GET | `/api/assessments/{assessment_id}/report/pdf` | Generate PDF report |
| GET | `/api/assessments/{assessment_id}/report/json` | Generate JSON report |
| GET | `/api/analytics/synthetic` | Retrieve synthetic analytics |

### Typical response codes

| HTTP status | Meaning |
|---|---|
| 200 | Successful retrieval or processing |
| 201 | Assessment successfully created |
| 204 | Assessment successfully deleted |
| 404 | Assessment not found |
| 422 | Invalid request data |
| 500 | Unexpected server-side error |

The precise response behavior is defined by the corresponding FastAPI route handlers.

---

## 18. Security and Privacy Safeguards

The application includes several defensive safeguards.

### No external account access

The system does not:
- Scrape social-media platforms.
- Enumerate social-media accounts.
- Access private profiles.
- Bypass platform privacy settings.
- Collect actual passwords or login credentials.
- Connect to external social-media APIs.

### Input validation

The backend validates:
- Required questionnaire fields.
- Exact question identifiers.
- Supported categorical answers.
- Normalized category assignments.
- Scoring input completeness and types.

Unexpected or invalid data is rejected.

### PDF output safety

Dynamic report text is XML-escaped before insertion into ReportLab paragraph markup.

### Local data protection

`.gitignore` excludes local environment files and SQLite database files while allowing example environment files.

### Security limitations

The application does not currently implement:
- User authentication.
- Multi-user ownership.
- Authorization based on assessment ownership.
- Persistent checklist completion.

Anyone who can access the API and knows an assessment ID may retrieve or delete that assessment.

Assessment IDs must not be treated as authorization credentials.

The application is intended for local educational use, not as a production multi-user service.

---

## 19. Testing Strategy and Verified Results

The project uses automated backend and frontend tests.

### Backend testing

Framework: Pytest and HTTPX.

Command:

```powershell
backend\.venv\Scripts\pytest.exe backend\tests -v
```

Latest verified result:

`64 passed, 1 warning`

Coverage includes:
- Health and questionnaire endpoints.
- Assessment validation and persistence.
- Assessment retrieval and deletion.
- Response normalization.
- Risk scoring and validation.
- Recommendation generation.
- PDF and JSON reporting.
- Synthetic analytics.
- Missing assessment handling.
- Report content and database immutability.

### Frontend testing

Framework: Vitest and React Testing Library.

Command:

```powershell
npm --prefix frontend test
```

Latest verified result:

- 2 test files passed.
- 14 tests passed.

Coverage includes:
- Questionnaire interaction.
- Dashboard rendering.
- Tab navigation.
- Deletion state synchronization.
- Recommendation display.
- Checklist interaction.

### TypeScript and production build

Command:

```powershell
npm --prefix frontend run build
```

Latest verified result:

`tsc -b && vite build` completed successfully.

### Python dependency verification

Command:

```powershell
backend\.venv\Scripts\python.exe -m pip check
```

Latest verified result:

`No broken requirements found.`

### Frontend dependency audit

The latest frontend audit identified two existing development-dependency vulnerabilities:

- `esbuild`: moderate severity.
- `vite`: high severity.

These findings remain unresolved. They were not addressed through major dependency upgrades during project completion.

The findings should be reassessed before future dependency or development-environment changes.

### Manual browser verification

The following workflows were also manually tested:

1. Frontend landing page loading.
2. Browser console error check.
3. Twenty-question questionnaire display.
4. Incomplete-section validation.
5. Assessment submission.
6. Risk score and category visualization.
7. Prioritized recommendation display.
8. Checklist interaction and tab navigation.
9. PDF and JSON report downloads.
10. Synthetic analytics and disclaimer.
11. Assessment deletion.
12. Backend `404` response after deletion.

---

## 20. Known Limitations

### Authentication and authorization

There is no user authentication or multi-user ownership mechanism.

Assessment identifiers are not authorization tokens.

### Educational scoring

The scoring methodology uses project-defined weights and deterministic heuristics.

The resulting score is not a scientifically validated probability of account compromise.

### Self-reported answers

The framework depends on the accuracy of user-provided answers.

It cannot independently verify actual social-media settings or account conditions.

### Checklist persistence

Checklist completion is stored in frontend memory only.

It is not persisted in SQLite.

### Synthetic analytics

The aggregate analytics are fixed demonstration values, not actual user statistics.

### Dependency audit

Two existing frontend development-dependency vulnerabilities remain documented and unresolved.

---

## 21. Future Enhancement Opportunities

Potential future improvements include:

1. Optional user authentication.
2. Per-user assessment ownership and access control.
3. Persistent checklist completion.
4. Assessment history and longitudinal comparisons.
5. Additional privacy awareness modules.
6. Multi-language support.
7. Enhanced accessibility and usability testing.
8. Expanded security testing before any production deployment.

These are future opportunities and are not represented as completed features.

---

## 22. Conclusion

The Social Media Privacy Risk Assessment Framework has completed all eight planned implementation phases.

The application provides a structured, non-invasive educational privacy assessment workflow with:

- A 20-indicator questionnaire.
- Eight-category response normalization.
- Weighted deterministic risk scoring.
- Four risk classifications.
- Prioritized privacy recommendations.
- An interactive React dashboard.
- A privacy improvement checklist.
- PDF and JSON report generation.
- Fixed synthetic aggregate analytics.
- Assessment retrieval and permanent deletion.

The application was verified through automated backend and frontend testing, a successful TypeScript and Vite production build, dependency checks, and manual local browser testing.

The project is a privacy-conscious educational framework with clearly documented technical and security limitations.

**Final project assessment: APPROVED WITH LIMITATIONS.**