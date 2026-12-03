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


def _create_sample_assessment(client: TestClient) -> tuple[str, dict[str, str]]:
    raw = {qid: "No" for qid in sorted(EXPECTED_QUESTION_IDS)}
    raw["q13"] = "Yes"
    raw["q1"] = "Not Sure"
    created = client.post("/api/assessments", json={"responses": raw}).json()
    return created["id"], raw


def test_pdf_report_download_and_preserves_db(client: TestClient) -> None:
    assessment_id, raw = _create_sample_assessment(client)
    resp = client.get(f"/api/assessments/{assessment_id}/report/pdf")
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert f"privacy_assessment_{assessment_id}.pdf" in resp.headers["content-disposition"]
    assert resp.content.startswith(b"%PDF")
    assert len(resp.content) > 500

    stored = client.get(f"/api/assessments/{assessment_id}").json()
    assert stored["responses"] == raw


def test_pdf_report_404_for_nonexistent_assessment(client: TestClient) -> None:
    resp = client.get("/api/assessments/00000000-0000-0000-0000-000000000000/report/pdf")
    assert resp.status_code == 404


def test_json_report_download_matches_services_and_preserves_db(
    client: TestClient,
) -> None:
    assessment_id, raw = _create_sample_assessment(client)
    score_data = client.post(f"/api/assessments/{assessment_id}/score").json()
    rec_data = client.post(f"/api/assessments/{assessment_id}/recommendations").json()

    resp = client.get(f"/api/assessments/{assessment_id}/report/json")
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/json"
    assert f"privacy_assessment_{assessment_id}.json" in resp.headers["content-disposition"]

    report = resp.json()
    assert report["report_metadata"]["assessment_id"] == assessment_id
    assert report["original_responses"] == raw
    assert report["overall_score"] == score_data["overall_score"]
    assert report["risk_level"] == score_data["risk_level"]
    assert report["category_scores"] == score_data["category_scores"]
    assert report["recommendations"] == rec_data["recommendations"]
    assert all(
        item["status"] == "Not tracked in this report"
        for item in report["checklist"]
    )

    stored = client.get(f"/api/assessments/{assessment_id}").json()
    assert stored["responses"] == raw


def test_json_report_404_for_nonexistent_assessment(client: TestClient) -> None:
    resp = client.get("/api/assessments/00000000-0000-0000-0000-000000000000/report/json")
    assert resp.status_code == 404


def test_synthetic_analytics_is_deterministic_and_labelled(client: TestClient) -> None:
    resp1 = client.get("/api/analytics/synthetic")
    resp2 = client.get("/api/analytics/synthetic")
    assert resp1.status_code == 200
    data1 = resp1.json()
    assert data1 == resp2.json()
    assert data1["data_label"] == "Synthetic Demonstration Data"
    assert "synthetic demonstration data" in data1["disclaimer"].lower()
    assert sum(data1["risk_level_distribution"].values()) == data1["simulated_assessment_count"]
    assert len(data1["category_average_scores"]) == 8


def test_pdf_report_escapes_xml_special_characters() -> None:
    from datetime import datetime, timezone
    from app.services.report_service import build_pdf_report

    pdf_bytes = build_pdf_report(
        assessment_id="id-<test>&1",
        created_at=datetime.now(timezone.utc),
        normalized={"normalized_responses": {"q1": "yes"}},
        scoring={
            "overall_score": 10,
            "risk_level": "LOW",
            "explanation": "Score < 20 & safe > 0",
            "category_scores": {"profile_visibility": 50.0},
            "category_weights": {"profile_visibility": 10},
            "indicator_contributions": [
                {
                    "question_id": "q1",
                    "normalized_answer": "yes",
                    "awarded_risk_points": 5.0,
                    "maximum_risk_points": 5.0,
                    "explanation": "Contains <tag> & > symbol",
                }
            ],
        },
        recommendations_data={
            "recommendations": [
                {
                    "priority": "Medium",
                    "title": "Check <Privacy> & Settings",
                    "question_id": "q1",
                    "explanation": "Review <settings> & > controls",
                    "actions": ["Use <Friends Only> & verify > 1 setting"],
                }
            ],
            "checklist": [
                {
                    "priority": "Medium",
                    "action": "Verify <Profile> & > audience",
                }
            ],
        },
    )
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 500
