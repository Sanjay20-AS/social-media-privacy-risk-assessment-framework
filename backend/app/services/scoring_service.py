from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from app.core.questionnaire import EXPECTED_QUESTION_IDS
from app.core.scoring_config import (
    CATEGORY_WEIGHTS,
    MAX_INDICATOR_POINTS,
    PROTECTIVE_POINTS,
    RISK_INCREASING_ANSWER,
    RISK_INCREASING_POINTS,
    UNKNOWN_POINTS,
    classify_risk_level,
)
from app.services.normalization_service import (
    NORMALIZATION_CATEGORIES,
    QUESTION_CATEGORY_MAP,
)

ALLOWED_NORMALIZED_VALUES = frozenset({"yes", "no", "unknown"})


def _round_half_up_int(value: float) -> int:
    return int(Decimal(str(value)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _indicator_explanation(question_id: str, normalized_answer: str) -> str:
    if normalized_answer == "unknown":
        return (
            f"{question_id}: Answered 'Not Sure' (unknown); awarded {UNKNOWN_POINTS} "
            f"of {MAX_INDICATOR_POINTS} risk points to reflect uncertainty."
        )
    if normalized_answer == RISK_INCREASING_ANSWER[question_id]:
        return (
            f"{question_id}: Risk-increasing response ('{normalized_answer}'); "
            f"awarded {RISK_INCREASING_POINTS} of {MAX_INDICATOR_POINTS} risk points."
        )
    return (
        f"{question_id}: Protective response ('{normalized_answer}'); "
        f"awarded {PROTECTIVE_POINTS} of {MAX_INDICATOR_POINTS} risk points."
    )


def calculate_assessment_risk(normalized_assessment: dict[str, Any]) -> dict[str, Any]:
    """Calculate deterministic category and overall risk scores from normalized data."""
    if not isinstance(normalized_assessment, dict):
        raise ValueError("Normalized assessment must be a dictionary.")

    categories = normalized_assessment.get("categories")
    normalized_responses = normalized_assessment.get("normalized_responses")

    if not isinstance(categories, dict):
        raise ValueError("Missing or invalid 'categories' mapping.")
    if set(categories.keys()) != set(NORMALIZATION_CATEGORIES):
        missing_cats = sorted(set(NORMALIZATION_CATEGORIES) - set(categories.keys()))
        extra_cats = sorted(set(categories.keys()) - set(NORMALIZATION_CATEGORIES))
        raise ValueError(
            f"Invalid categories. Missing: {missing_cats}, Unexpected: {extra_cats}"
        )

    if not isinstance(normalized_responses, dict):
        raise ValueError("Missing or invalid 'normalized_responses' mapping.")

    provided_ids = set(normalized_responses.keys())
    if provided_ids != EXPECTED_QUESTION_IDS:
        missing_q = sorted(EXPECTED_QUESTION_IDS - provided_ids)
        extra_q = sorted(provided_ids - EXPECTED_QUESTION_IDS)
        raise ValueError(
            f"Invalid question IDs. Missing: {missing_q}, Unexpected: {extra_q}"
        )

    for qid, val in normalized_responses.items():
        if not isinstance(val, str) or val not in ALLOWED_NORMALIZED_VALUES:
            raise ValueError(
                f"Invalid normalized value for {qid}: {val!r}. "
                f"Allowed: {sorted(ALLOWED_NORMALIZED_VALUES)}"
            )

    seen_in_categories: set[str] = set()
    for category in NORMALIZATION_CATEGORIES:
        cat_questions = categories[category]
        if not isinstance(cat_questions, dict) or not cat_questions:
            raise ValueError(f"Category '{category}' must be a non-empty dictionary.")
        for qid in cat_questions:
            if qid not in EXPECTED_QUESTION_IDS:
                raise ValueError(f"Unexpected question ID '{qid}' in category '{category}'.")
            if qid in seen_in_categories:
                raise ValueError(f"Duplicate question ID '{qid}' across categories.")
            if QUESTION_CATEGORY_MAP[qid] != category:
                raise ValueError(
                    f"Question ID '{qid}' belongs to '{QUESTION_CATEGORY_MAP[qid]}', "
                    f"not '{category}'."
                )
            seen_in_categories.add(qid)

    if seen_in_categories != EXPECTED_QUESTION_IDS:
        missing_in_cats = sorted(EXPECTED_QUESTION_IDS - seen_in_categories)
        raise ValueError(
            f"Missing question IDs in category mappings: {missing_in_cats}"
        )

    indicator_contributions: list[dict[str, Any]] = []
    indicator_points: dict[str, float] = {}
    unknown_count = 0

    for qid in sorted(EXPECTED_QUESTION_IDS, key=lambda x: int(x[1:])):
        ans = normalized_responses[qid]
        if ans == "unknown":
            points = UNKNOWN_POINTS
            unknown_count += 1
        elif ans == RISK_INCREASING_ANSWER[qid]:
            points = RISK_INCREASING_POINTS
        else:
            points = PROTECTIVE_POINTS

        indicator_points[qid] = points
        indicator_contributions.append(
            {
                "question_id": qid,
                "normalized_answer": ans,
                "awarded_risk_points": points,
                "maximum_risk_points": MAX_INDICATOR_POINTS,
                "explanation": _indicator_explanation(qid, ans),
            }
        )

    category_scores: dict[str, float] = {}
    weighted_sum = 0.0

    for category in NORMALIZATION_CATEGORIES:
        cat_questions = categories[category]
        if not isinstance(cat_questions, dict) or not cat_questions:
            raise ValueError(f"Category '{category}' must contain at least one indicator.")
        cat_awarded = sum(indicator_points[qid] for qid in cat_questions)
        cat_max = len(cat_questions) * MAX_INDICATOR_POINTS
        cat_score = round((cat_awarded / cat_max) * 100.0, 2)
        category_scores[category] = cat_score
        weighted_sum += cat_score * CATEGORY_WEIGHTS[category]

    overall_score = _round_half_up_int(weighted_sum / 100.0)
    overall_score = max(0, min(100, overall_score))
    risk_level = classify_risk_level(overall_score)

    return {
        "assessment_id": normalized_assessment.get("assessment_id"),
        "overall_score": overall_score,
        "risk_level": risk_level,
        "category_scores": category_scores,
        "category_weights": dict(CATEGORY_WEIGHTS),
        "indicator_contributions": indicator_contributions,
        "unknown_answer_count": unknown_count,
        "total_questions": len(EXPECTED_QUESTION_IDS),
        "explanation": (
            f"Overall educational privacy risk score is {overall_score}/100 ({risk_level}) "
            f"with {unknown_count} 'Not Sure' (unknown) response(s)."
        ),
    }
