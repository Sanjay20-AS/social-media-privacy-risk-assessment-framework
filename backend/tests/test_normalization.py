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
    NORMALIZATION_CATEGORIES,
    QUESTION_CATEGORY_MAP,
    normalize_assessment_responses,
)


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


def _sample_responses(default: str = "No") -> dict[str, str]:
    return {qid: default for qid in sorted(EXPECTED_QUESTION_IDS)}


def test_all_20_question_ids_mapped_exactly_once() -> None:
    assert set(QUESTION_CATEGORY_MAP.keys()) == EXPECTED_QUESTION_IDS
    assert len(QUESTION_CATEGORY_MAP) == 20


def test_all_eight_categories_present_in_output() -> None:
    result = normalize_assessment_responses(_sample_responses())
    categories = result["categories"]
    assert isinstance(categories, dict)
    assert tuple(categories.keys()) == NORMALIZATION_CATEGORIES
    assert len(categories) == 8


def test_yes_no_not_sure_conversion() -> None:
    responses = _sample_responses("No")
    responses["q1"] = "Yes"
    responses["q2"] = "No"
    responses["q3"] = "Not Sure"

    result = normalize_assessment_responses(responses)
    normalized = result["normalized_responses"]
    assert normalized["q1"] == "yes"
    assert normalized["q2"] == "no"
    assert normalized["q3"] == "unknown"


def test_all_three_values_handled_across_full_questionnaire() -> None:
    cycle = ["Yes", "No", "Not Sure"]
    responses = {
        f"q{i}": cycle[(i - 1) % 3] for i in range(1, 21)
    }
    result = normalize_assessment_responses(responses)
    normalized = result["normalized_responses"]
    assert len(normalized) == 20
    assert set(normalized.values()) == {"yes", "no", "unknown"}


def test_missing_question_ids_rejected() -> None:
    incomplete = _sample_responses()
    incomplete.pop("q20")
    with pytest.raises(ValueError, match="Missing answers"):
        normalize_assessment_responses(incomplete)


def test_unexpected_question_ids_rejected() -> None:
    invalid = _sample_responses()
    invalid["q99"] = "Yes"
    with pytest.raises(ValueError, match="Unexpected question IDs"):
        normalize_assessment_responses(invalid)


def test_invalid_response_values_rejected() -> None:
    invalid = _sample_responses()
    invalid["q1"] = "Maybe"
    with pytest.raises(ValueError, match="Invalid answer values"):
        normalize_assessment_responses(invalid)


def test_normalized_output_is_deterministic() -> None:
    responses = _sample_responses("Not Sure")
    first = normalize_assessment_responses(responses, assessment_id="abc-123")
    second = normalize_assessment_responses(dict(reversed(list(responses.items()))), assessment_id="abc-123")
    assert first == second


def test_normalize_endpoint_returns_expected_structure_and_does_not_modify_db(
    client: TestClient,
) -> None:
    payload_responses = _sample_responses("No")
    payload_responses["q1"] = "Yes"
    payload_responses["q13"] = "Not Sure"

    created = client.post("/api/assessments", json={"responses": payload_responses}).json()
    assessment_id = created["id"]

    norm_resp = client.post(f"/api/assessments/{assessment_id}/normalize")
    assert norm_resp.status_code == 200
    data = norm_resp.json()
    assert data["assessment_id"] == assessment_id
    assert data["total_questions"] == 20
    assert len(data["categories"]) == 8
    assert data["categories"]["profile_visibility"]["q1"] == "yes"
    assert data["categories"]["authentication_security"]["q13"] == "unknown"

    # Verify original stored responses are unchanged
    stored = client.get(f"/api/assessments/{assessment_id}").json()
    assert stored["responses"] == payload_responses


def test_normalize_unknown_assessment_returns_404(client: TestClient) -> None:
    resp = client.post("/api/assessments/00000000-0000-0000-0000-000000000000/normalize")
    assert resp.status_code == 404
