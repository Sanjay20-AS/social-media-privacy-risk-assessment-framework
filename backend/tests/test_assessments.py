from collections.abc import Generator
import os
import sys
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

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


def _valid_responses() -> dict[str, str]:
    return {qid: "No" for qid in sorted(EXPECTED_QUESTION_IDS)}


def test_health_endpoint_regression(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"


def test_questionnaire_returns_all_20_questions_and_sections(client: TestClient) -> None:
    response = client.get("/api/questionnaire")
    assert response.status_code == 200
    data = response.json()
    assert data["total_questions"] == 20
    assert len(data["questions"]) == 20
    assert len(data["sections"]) == 4
    section_ids = [s["id"] for s in data["sections"]]
    assert section_ids == ["section_a", "section_b", "section_c", "section_d"]


def test_valid_assessment_submission_and_retrieval(client: TestClient) -> None:
    payload = {"responses": _valid_responses()}
    create_resp = client.post("/api/assessments", json=payload)
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert "id" in created
    assert "created_at" in created
    assert created["responses"] == payload["responses"]

    get_resp = client.get(f"/api/assessments/{created['id']}")
    assert get_resp.status_code == 200
    retrieved = get_resp.json()
    assert retrieved["id"] == created["id"]
    assert retrieved["responses"] == payload["responses"]


def test_missing_answer_is_rejected(client: TestClient) -> None:
    incomplete = _valid_responses()
    incomplete.pop("q20")
    response = client.post("/api/assessments", json={"responses": incomplete})
    assert response.status_code == 422


def test_invalid_question_id_is_rejected(client: TestClient) -> None:
    invalid = _valid_responses()
    invalid.pop("q20")
    invalid["q99"] = "Yes"
    response = client.post("/api/assessments", json={"responses": invalid})
    assert response.status_code == 422


def test_invalid_answer_value_is_rejected(client: TestClient) -> None:
    invalid = _valid_responses()
    invalid["q1"] = "Maybe"
    response = client.post("/api/assessments", json={"responses": invalid})
    assert response.status_code == 422


def test_extra_response_fields_are_rejected(client: TestClient) -> None:
    response = client.post(
        "/api/assessments",
        json={"responses": _valid_responses(), "unexpected_field": "evil"},
    )
    assert response.status_code == 422


def test_empty_submission_is_rejected(client: TestClient) -> None:
    response = client.post("/api/assessments", json={"responses": {}})
    assert response.status_code == 422


def test_get_nonexistent_assessment_returns_404(client: TestClient) -> None:
    response = client.get("/api/assessments/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404


def test_delete_existing_assessment_and_verify_other_records_unaffected(
    client: TestClient,
) -> None:
    first = client.post("/api/assessments", json={"responses": _valid_responses()}).json()
    second = client.post("/api/assessments", json={"responses": _valid_responses()}).json()

    del_resp = client.delete(f"/api/assessments/{first['id']}")
    assert del_resp.status_code == 204

    get_deleted = client.get(f"/api/assessments/{first['id']}")
    assert get_deleted.status_code == 404

    get_other = client.get(f"/api/assessments/{second['id']}")
    assert get_other.status_code == 200
    assert get_other.json()["id"] == second["id"]


def test_delete_nonexistent_assessment_returns_404(client: TestClient) -> None:
    response = client.delete("/api/assessments/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404
