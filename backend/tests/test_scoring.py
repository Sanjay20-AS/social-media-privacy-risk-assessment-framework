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
from app.core.scoring_config import CATEGORY_WEIGHTS, classify_risk_level  # noqa: E402
from app.database.session import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.services.normalization_service import normalize_assessment_responses  # noqa: E402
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


def _normalized(default: str = "No") -> dict[str, object]:
    raw = {qid: default for qid in sorted(EXPECTED_QUESTION_IDS)}
    return normalize_assessment_responses(raw)


def test_category_weights_total_100() -> None:
    assert sum(CATEGORY_WEIGHTS.values()) == 100
    assert len(CATEGORY_WEIGHTS) == 8


def test_all_protective_responses_score_zero_low() -> None:
    result = calculate_assessment_risk(_normalized("No"))
    assert result["overall_score"] == 0
    assert result["risk_level"] == "LOW"
    assert result["unknown_answer_count"] == 0
    assert all(score == 0.0 for score in result["category_scores"].values())


def test_all_risk_increasing_responses_score_100_critical() -> None:
    result = calculate_assessment_risk(_normalized("Yes"))
    assert result["overall_score"] == 100
    assert result["risk_level"] == "CRITICAL"
    assert result["unknown_answer_count"] == 0
    assert all(score == 100.0 for score in result["category_scores"].values())


def test_all_unknown_responses_score_50_high() -> None:
    result = calculate_assessment_risk(_normalized("Not Sure"))
    assert result["overall_score"] == 50
    assert result["risk_level"] == "HIGH"
    assert result["unknown_answer_count"] == 20
    assert all(score == 50.0 for score in result["category_scores"].values())


def test_mixed_responses_weighted_score_and_contributions() -> None:
    raw = {qid: "No" for qid in sorted(EXPECTED_QUESTION_IDS)}
    # authentication_security (weight 20): q12=Yes (5), q13=No (0), q14=Not Sure (2.5) -> 7.5/15 = 50.0%
    raw["q12"] = "Yes"
    raw["q14"] = "Not Sure"
    # third_party_access (weight 10): q11=Yes (5) -> 5/5 = 100.0%
    raw["q11"] = "Yes"

    result = calculate_assessment_risk(normalize_assessment_responses(raw))
    assert result["category_scores"]["authentication_security"] == 50.0
    assert result["category_scores"]["third_party_access"] == 100.0
    # Weighted sum = 50*20 + 100*10 = 2000 -> /100 = 20
    assert result["overall_score"] == 20
    assert result["risk_level"] == "LOW"
    assert result["unknown_answer_count"] == 1
    assert len(result["indicator_contributions"]) == 20
    q12_contrib = next(c for c in result["indicator_contributions"] if c["question_id"] == "q12")
    assert q12_contrib["awarded_risk_points"] == 5.0
    assert q12_contrib["maximum_risk_points"] == 5.0


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (0, "LOW"),
        (20, "LOW"),
        (21, "MODERATE"),
        (40, "MODERATE"),
        (41, "HIGH"),
        (70, "HIGH"),
        (71, "CRITICAL"),
        (100, "CRITICAL"),
    ],
)
def test_risk_classification_boundaries(score: int, expected: str) -> None:
    assert classify_risk_level(score) == expected


def test_missing_question_rejected() -> None:
    norm = _normalized("No")
    norm["normalized_responses"].pop("q20")  # type: ignore[attr-defined]
    with pytest.raises(ValueError, match="Invalid question IDs"):
        calculate_assessment_risk(norm)


def test_unexpected_question_rejected() -> None:
    norm = _normalized("No")
    norm["normalized_responses"]["q99"] = "yes"  # type: ignore[index]
    with pytest.raises(ValueError, match="Invalid question IDs"):
        calculate_assessment_risk(norm)


def test_invalid_normalized_value_rejected() -> None:
    norm = _normalized("No")
    norm["normalized_responses"]["q1"] = "maybe"  # type: ignore[index]
    with pytest.raises(ValueError, match="Invalid normalized value"):
        calculate_assessment_risk(norm)


def test_missing_category_rejected() -> None:
    norm = _normalized("No")
    norm["categories"].pop("profile_visibility")  # type: ignore[attr-defined]
    with pytest.raises(ValueError, match="Invalid categories"):
        calculate_assessment_risk(norm)


def test_deterministic_repeated_calculations() -> None:
    norm = _normalized("Not Sure")
    first = calculate_assessment_risk(norm)
    second = calculate_assessment_risk(norm)
    assert first == second


def test_score_endpoint_404_for_unknown_assessment(client: TestClient) -> None:
    resp = client.post("/api/assessments/00000000-0000-0000-0000-000000000000/score")
    assert resp.status_code == 404


def test_score_endpoint_returns_expected_score_and_preserves_db(client: TestClient) -> None:
    raw = {qid: "No" for qid in sorted(EXPECTED_QUESTION_IDS)}
    raw["q11"] = "Yes"
    created = client.post("/api/assessments", json={"responses": raw}).json()
    assessment_id = created["id"]

    score_resp = client.post(f"/api/assessments/{assessment_id}/score")
    assert score_resp.status_code == 200
    data = score_resp.json()
    assert data["assessment_id"] == assessment_id
    assert data["overall_score"] == 10
    assert data["risk_level"] == "LOW"
    assert data["unknown_answer_count"] == 0
    assert data["total_questions"] == 20

    # Verify original SQLite assessment remains unchanged
    stored = client.get(f"/api/assessments/{assessment_id}").json()
    assert stored["responses"] == raw


def test_duplicate_question_id_across_categories_rejected() -> None:
    norm = _normalized("No")
    norm["categories"]["personal_information_exposure"]["q1"] = "no"  # type: ignore[index]
    with pytest.raises(ValueError, match="Duplicate question ID"):
        calculate_assessment_risk(norm)


def test_missing_question_id_in_category_mappings_rejected() -> None:
    norm = _normalized("No")
    norm["categories"]["personal_information_exposure"].pop("q2")  # type: ignore[attr-defined]
    with pytest.raises(ValueError, match="Missing question IDs in category mappings"):
        calculate_assessment_risk(norm)


def test_unexpected_question_id_in_category_mappings_rejected() -> None:
    norm = _normalized("No")
    norm["categories"]["profile_visibility"]["q99"] = "no"  # type: ignore[index]
    with pytest.raises(ValueError, match="Unexpected question ID"):
        calculate_assessment_risk(norm)


def test_question_assigned_to_wrong_category_rejected() -> None:
    norm = _normalized("No")
    norm["categories"]["profile_visibility"].pop("q1")  # type: ignore[attr-defined]
    norm["categories"]["personal_information_exposure"]["q1"] = "no"  # type: ignore[index]
    with pytest.raises(ValueError, match="belongs to 'profile_visibility'"):
        calculate_assessment_risk(norm)


@pytest.mark.parametrize("bad_value", [123, ["yes"], {"value": "yes"}, None])
def test_non_string_and_null_normalized_values_rejected(bad_value: object) -> None:
    norm = _normalized("No")
    norm["normalized_responses"]["q1"] = bad_value  # type: ignore[index]
    with pytest.raises(ValueError, match="Invalid normalized value"):
        calculate_assessment_risk(norm)
