from typing import Any


def get_synthetic_analytics() -> dict[str, Any]:
    """Return deterministic, explicitly labelled synthetic demonstration analytics.

    This service never queries the SQLite database or real user assessments.
    """
    return {
        "data_label": "Synthetic Demonstration Data",
        "disclaimer": (
            "All analytics shown here are synthetic demonstration data and do not "
            "represent actual user assessments."
        ),
        "simulated_assessment_count": 120,
        "simulated_average_score": 43.5,
        "risk_level_distribution": {
            "LOW": 24,
            "MODERATE": 42,
            "HIGH": 39,
            "CRITICAL": 15,
        },
        "category_average_scores": {
            "profile_visibility": 48.0,
            "personal_information_exposure": 41.25,
            "contact_location_exposure": 38.5,
            "social_interaction_controls": 44.0,
            "third_party_access": 52.5,
            "authentication_security": 36.0,
            "suspicious_activity_awareness": 46.5,
            "historical_content_exposure": 51.0,
        },
        "common_weaknesses": [
            {
                "question_id": "q11",
                "indicator": "Third-party application access",
                "affected_percentage": 52.5,
            },
            {
                "question_id": "q19",
                "indicator": "Historical posts",
                "affected_percentage": 51.0,
            },
            {
                "question_id": "q1",
                "indicator": "Profile visibility",
                "affected_percentage": 48.0,
            },
            {
                "question_id": "q17",
                "indicator": "Suspicious links and messages",
                "affected_percentage": 46.5,
            },
            {
                "question_id": "q9",
                "indicator": "Friend and follower controls",
                "affected_percentage": 44.0,
            },
        ],
    }
