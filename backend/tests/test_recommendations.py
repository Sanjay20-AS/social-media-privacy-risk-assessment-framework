from collections.abc import Generator
import os
import sys
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from fastapi.testclient import TestClient  # noqa: E402
import pytest  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session, sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.questionnaire import EXPECTED_QUESTION_IDS  # noqa: E402
from app.database.session import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.services.normalization_service import (  # noqa: E402
    QUESTION_CATEGORY_MAP,
    normalize_assessment_responses,
)
from app.services.recommendation_service import (  # noqa: E402
    RECOMMENDATION_CATALOG,
    generate_recommendations,
)
from app.services.scoring_service import calculate_assessment_risk  # noqa: E402


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
        class_=Session,
    )
    Base.metadata.create_all(bind=engine)

    def override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


def _run_pipeline(raw_responses: dict[str, str]) -> dict[str, object]:
    norm = normalize_assessment_responses(raw_responses)
    scored = calculate_assessment_risk(norm)
    return generate_recommendations(norm, scored)


def test_catalog_covers_all_20_indicators() -> None:
    assert set(RECOMMENDATION_CATALOG.keys()) == EXPECTED_QUESTION_IDS
    assert len(RECOMMENDATION_CATALOG) == 20
    for qid, entry in RECOMMENDATION_CATALOG.items():
        assert entry["unknown_actions"], f"{qid} missing unknown_actions"
        assert entry["unknown_actions"] != entry["actions"], f"{qid} reuses confirmed-risk actions"
        assert any("if your review confirms" in a.lower() for a in entry["unknown_actions"]), (
            f"{qid} missing conditional corrective step"
        )


def test_all_protective_answers_generate_no_recommendations() -> None:
    raw = {qid: "No" for qid in sorted(EXPECTED_QUESTION_IDS)}
    result = _run_pipeline(raw)
    assert result["total_recommendations"] == 0
    assert result["recommendations"] == []
    assert result["checklist"] == []


def test_all_risk_increasing_answers_generate_20_recommendations() -> None:
    raw = {qid: "Yes" for qid in sorted(EXPECTED_QUESTION_IDS)}
    result = _run_pipeline(raw)
    assert result["total_recommendations"] == 20
    assert len(result["recommendations"]) == 20
    assert len(result["checklist"]) == 20


def test_unknown_answers_generate_review_guidance_with_low_priority() -> None:
    raw = {qid: "No" for qid in sorted(EXPECTED_QUESTION_IDS)}
    raw["q13"] = "Not Sure"
    result = _run_pipeline(raw)
    assert result["total_recommendations"] == 1
    rec = result["recommendations"][0]
    assert rec["question_id"] == "q13"
    assert rec["priority"] == "Low"
    assert "verify" in rec["explanation"].lower() or "review" in rec["explanation"].lower()
    assert rec["actions"] == RECOMMENDATION_CATALOG["q13"]["unknown_actions"]
    assert result["checklist"][0]["action"].startswith("Verify:")


def test_priority_assignment_and_category_mapping() -> None:
    raw = {qid: "No" for qid in sorted(EXPECTED_QUESTION_IDS)}
    raw["q13"] = "Yes"  # authentication_security (weight 20) -> Critical
    raw["q3"] = "Yes"   # contact_location_exposure (weight 15) -> High
    raw["q1"] = "Yes"   # profile_visibility (weight 10) -> Medium
    raw["q19"] = "Not Sure"  # unknown -> Low

    result = _run_pipeline(raw)
    recs = result["recommendations"]
    assert [r["priority"] for r in recs] == ["Critical", "High", "Medium", "Low"]
    for rec in recs:
        assert rec["category"] == QUESTION_CATEGORY_MAP[rec["question_id"]]


def test_recommendation_and_checklist_consistency() -> None:
    raw = {qid: "No" for qid in sorted(EXPECTED_QUESTION_IDS)}
    raw["q12"] = "Yes"
    raw["q4"] = "Not Sure"
    result = _run_pipeline(raw)
    recs = result["recommendations"]
    checklist = result["checklist"]
    assert len(recs) == len(checklist) == 2
    for rec, chk in zip(recs, checklist):
        assert rec["checklist_item_id"] == chk["id"]
        assert rec["question_id"] == chk["question_id"]
        assert rec["category"] == chk["category"]
        assert rec["priority"] == chk["priority"]


def test_recommendations_are_deterministic() -> None:
    raw = {qid: "Not Sure" for qid in sorted(EXPECTED_QUESTION_IDS)}
    first = _run_pipeline(raw)
    second = _run_pipeline(raw)
    assert first == second


def test_recommendations_endpoint_404_for_unknown_assessment(client: TestClient) -> None:
    resp = client.post("/api/assessments/00000000-0000-0000-0000-000000000000/recommendations")
    assert resp.status_code == 404


def test_recommendations_endpoint_returns_expected_structure_and_preserves_db(
    client: TestClient,
) -> None:
    raw = {qid: "No" for qid in sorted(EXPECTED_QUESTION_IDS)}
    raw["q13"] = "Yes"
    created = client.post("/api/assessments", json={"responses": raw}).json()
    assessment_id = created["id"]

    score_resp = client.post(f"/api/assessments/{assessment_id}/score")
    assert score_resp.status_code == 200
    score_data = score_resp.json()

    rec_resp = client.post(f"/api/assessments/{assessment_id}/recommendations")
    assert rec_resp.status_code == 200
    data = rec_resp.json()
    assert data["assessment_id"] == assessment_id
    assert data["overall_score"] == score_data["overall_score"] == 7
    assert data["risk_level"] == score_data["risk_level"] == "LOW"
    assert data["total_recommendations"] == 1
    assert data["recommendations"][0]["question_id"] == "q13"
    assert data["recommendations"][0]["priority"] == "Critical"
    assert data["checklist"][0]["id"] == "CHK-Q13"

    # Verify stored SQLite assessment remains unchanged
    stored = client.get(f"/api/assessments/{assessment_id}").json()
    assert stored["responses"] == raw
