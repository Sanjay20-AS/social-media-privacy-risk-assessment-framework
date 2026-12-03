from typing import Final

from app.core.questionnaire import ALLOWED_ANSWERS, EXPECTED_QUESTION_IDS

NORMALIZATION_CATEGORIES: Final[tuple[str, ...]] = (
    "profile_visibility",
    "personal_information_exposure",
    "contact_location_exposure",
    "social_interaction_controls",
    "third_party_access",
    "authentication_security",
    "suspicious_activity_awareness",
    "historical_content_exposure",
)

RESPONSE_NORMALIZATION_MAP: Final[dict[str, str]] = {
    "Yes": "yes",
    "No": "no",
    "Not Sure": "unknown",
}

QUESTION_CATEGORY_MAP: Final[dict[str, str]] = {
    "q1": "profile_visibility",
    "q2": "personal_information_exposure",
    "q3": "contact_location_exposure",
    "q4": "contact_location_exposure",
    "q5": "personal_information_exposure",
    "q6": "personal_information_exposure",
    "q7": "personal_information_exposure",
    "q8": "profile_visibility",
    "q9": "social_interaction_controls",
    "q10": "social_interaction_controls",
    "q11": "third_party_access",
    "q12": "authentication_security",
    "q13": "authentication_security",
    "q14": "authentication_security",
    "q15": "suspicious_activity_awareness",
    "q16": "social_interaction_controls",
    "q17": "suspicious_activity_awareness",
    "q18": "contact_location_exposure",
    "q19": "historical_content_exposure",
    "q20": "suspicious_activity_awareness",
}


def normalize_assessment_responses(
    responses: dict[str, str],
    assessment_id: str | None = None,
) -> dict[str, object]:
    """Convert validated q1-q20 categorical responses into grouped normalized features."""
    if not isinstance(responses, dict) or not responses:
        raise ValueError("Responses must be a non-empty dictionary.")

    provided_ids = set(responses.keys())
    missing = sorted(EXPECTED_QUESTION_IDS - provided_ids)
    if missing:
        raise ValueError(f"Missing answers for question IDs: {', '.join(missing)}")

    unexpected = sorted(provided_ids - EXPECTED_QUESTION_IDS)
    if unexpected:
        raise ValueError(f"Unexpected question IDs: {', '.join(unexpected)}")

    allowed = set(ALLOWED_ANSWERS)
    invalid = [f"{qid}={ans!r}" for qid, ans in responses.items() if ans not in allowed]
    if invalid:
        raise ValueError(
            f"Invalid answer values ({', '.join(invalid)}). "
            f"Allowed values: {', '.join(ALLOWED_ANSWERS)}."
        )

    categories: dict[str, dict[str, str]] = {
        category: {} for category in NORMALIZATION_CATEGORIES
    }
    normalized_responses: dict[str, str] = {}

    for qid in sorted(EXPECTED_QUESTION_IDS, key=lambda x: int(x[1:])):
        normalized_value = RESPONSE_NORMALIZATION_MAP[responses[qid]]
        category = QUESTION_CATEGORY_MAP[qid]
        categories[category][qid] = normalized_value
        normalized_responses[qid] = normalized_value

    return {
        "assessment_id": assessment_id,
        "categories": categories,
        "normalized_responses": normalized_responses,
        "total_questions": len(EXPECTED_QUESTION_IDS),
    }
