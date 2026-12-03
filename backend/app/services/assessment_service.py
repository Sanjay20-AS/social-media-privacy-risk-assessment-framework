from sqlalchemy.orm import Session

from app.core.questionnaire import QUESTIONS, SECTIONS
from app.models.assessment import Assessment


def get_questionnaire_data() -> dict[str, object]:
    """Return the authoritative questionnaire sections and 20 privacy questions."""
    return {
        "sections": SECTIONS,
        "questions": QUESTIONS,
        "total_questions": len(QUESTIONS),
    }


def create_assessment(db: Session, responses: dict[str, str]) -> Assessment:
    """Persist a validated categorical assessment in SQLite."""
    assessment = Assessment(responses=responses)
    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    return assessment


def get_assessment_by_id(db: Session, assessment_id: str) -> Assessment | None:
    """Retrieve a saved assessment by its UUID identifier."""
    return db.get(Assessment, assessment_id)


def delete_assessment_by_id(db: Session, assessment_id: str) -> bool:
    """Permanently delete a saved assessment by its UUID identifier."""
    assessment = db.get(Assessment, assessment_id)
    if assessment is None:
        return False
    db.delete(assessment)
    db.commit()
    return True
