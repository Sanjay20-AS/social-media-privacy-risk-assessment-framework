from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.questionnaire import ALLOWED_ANSWERS, EXPECTED_QUESTION_IDS


class SectionSchema(BaseModel):
    id: str
    title: str


class QuestionSchema(BaseModel):
    id: str
    number: int
    section_id: str
    indicator: str
    question: str
    explanation: str
    options: list[str]


class QuestionnaireResponseSchema(BaseModel):
    sections: list[SectionSchema]
    questions: list[QuestionSchema]
    total_questions: int


class AssessmentCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    responses: dict[str, str] = Field(
        ...,
        description="Mapping of question ID (q1..q20) to categorical answer (Yes, No, Not Sure).",
    )

    @field_validator("responses")
    @classmethod
    def validate_responses(cls, value: dict[str, str]) -> dict[str, str]:
        if not value:
            raise ValueError("Responses cannot be empty.")

        provided_ids = set(value.keys())
        missing = sorted(EXPECTED_QUESTION_IDS - provided_ids)
        if missing:
            raise ValueError(f"Missing answers for question IDs: {', '.join(missing)}")

        unexpected = sorted(provided_ids - EXPECTED_QUESTION_IDS)
        if unexpected:
            raise ValueError(f"Unexpected question IDs: {', '.join(unexpected)}")

        allowed = set(ALLOWED_ANSWERS)
        invalid_answers = [
            f"{qid}={ans!r}" for qid, ans in value.items() if ans not in allowed
        ]
        if invalid_answers:
            raise ValueError(
                f"Invalid answer values ({', '.join(invalid_answers)}). "
                f"Allowed values: {', '.join(ALLOWED_ANSWERS)}."
            )

        return value


class AssessmentResponseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    responses: dict[str, str]


class NormalizedAssessmentResponseSchema(BaseModel):
    assessment_id: str | None = None
    categories: dict[str, dict[str, str]]
    normalized_responses: dict[str, str]
    total_questions: int


class IndicatorContributionSchema(BaseModel):
    question_id: str
    normalized_answer: str
    awarded_risk_points: float
    maximum_risk_points: float
    explanation: str


class ScoringResponseSchema(BaseModel):
    assessment_id: str | None = None
    overall_score: int
    risk_level: str
    category_scores: dict[str, float]
    category_weights: dict[str, int]
    indicator_contributions: list[IndicatorContributionSchema]
    unknown_answer_count: int
    total_questions: int
    explanation: str


class RecommendationItemSchema(BaseModel):
    recommendation_id: str
    question_id: str
    category: str
    title: str
    explanation: str
    priority: str
    actions: list[str]
    checklist_item_id: str


class ChecklistItemSchema(BaseModel):
    id: str
    question_id: str
    category: str
    priority: str
    action: str


class RecommendationsResponseSchema(BaseModel):
    assessment_id: str | None = None
    overall_score: int
    risk_level: str
    total_recommendations: int
    recommendations: list[RecommendationItemSchema]
    checklist: list[ChecklistItemSchema]


class CommonWeaknessSchema(BaseModel):
    question_id: str
    indicator: str
    affected_percentage: float


class SyntheticAnalyticsResponseSchema(BaseModel):
    data_label: str
    disclaimer: str
    simulated_assessment_count: int
    simulated_average_score: float
    risk_level_distribution: dict[str, int]
    category_average_scores: dict[str, float]
    common_weaknesses: list[CommonWeaknessSchema]
