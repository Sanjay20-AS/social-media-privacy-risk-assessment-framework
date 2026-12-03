from typing import Final

from app.core.questionnaire import EXPECTED_QUESTION_IDS

MAX_INDICATOR_POINTS: Final[float] = 5.0
RISK_INCREASING_POINTS: Final[float] = 5.0
PROTECTIVE_POINTS: Final[float] = 0.0
UNKNOWN_POINTS: Final[float] = 2.5

CATEGORY_WEIGHTS: Final[dict[str, int]] = {
    "profile_visibility": 10,
    "personal_information_exposure": 15,
    "contact_location_exposure": 15,
    "social_interaction_controls": 10,
    "third_party_access": 10,
    "authentication_security": 20,
    "suspicious_activity_awareness": 10,
    "historical_content_exposure": 10,
}

RISK_INCREASING_ANSWER: Final[dict[str, str]] = {
    qid: "yes" for qid in sorted(EXPECTED_QUESTION_IDS, key=lambda x: int(x[1:]))
}

RISK_BANDS: Final[tuple[tuple[int, int, str], ...]] = (
    (0, 20, "LOW"),
    (21, 40, "MODERATE"),
    (41, 70, "HIGH"),
    (71, 100, "CRITICAL"),
)


def classify_risk_level(overall_score: int) -> str:
    """Map an integer overall score (0-100) to its risk classification band."""
    for low, high, label in RISK_BANDS:
        if low <= overall_score <= high:
            return label
    raise ValueError(f"Overall score out of range (0-100): {overall_score}")
