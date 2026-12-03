import json

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.assessment import (
    AssessmentCreateRequest,
    AssessmentResponseSchema,
    NormalizedAssessmentResponseSchema,
    QuestionnaireResponseSchema,
    RecommendationsResponseSchema,
    ScoringResponseSchema,
)
from app.services.assessment_service import (
    create_assessment,
    delete_assessment_by_id,
    get_assessment_by_id,
    get_questionnaire_data,
)
from app.services.normalization_service import normalize_assessment_responses
from app.services.recommendation_service import generate_recommendations
from app.services.report_service import build_json_report, build_pdf_report
from app.services.scoring_service import calculate_assessment_risk

router = APIRouter(tags=["assessments"])


@router.get(
    "/questionnaire",
    response_model=QuestionnaireResponseSchema,
    summary="Get privacy self-assessment questionnaire",
)
def get_questionnaire() -> dict[str, object]:
    """Return the authoritative 20-indicator privacy questionnaire."""
    return get_questionnaire_data()


@router.post(
    "/assessments",
    response_model=AssessmentResponseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Submit completed privacy assessment",
)
def submit_assessment(
    payload: AssessmentCreateRequest,
    db: Session = Depends(get_db),
) -> AssessmentResponseSchema:
    """Validate and save a completed 20-question categorical assessment."""
    try:
        assessment = create_assessment(db, payload.responses)
        return AssessmentResponseSchema.model_validate(assessment)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to save assessment at this time.",
        )


@router.get(
    "/assessments/{assessment_id}",
    response_model=AssessmentResponseSchema,
    summary="Retrieve a saved privacy assessment",
)
def read_assessment(
    assessment_id: str,
    db: Session = Depends(get_db),
) -> AssessmentResponseSchema:
    """Retrieve a previously submitted assessment by its identifier."""
    assessment = get_assessment_by_id(db, assessment_id)
    if assessment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment not found.",
        )
    return AssessmentResponseSchema.model_validate(assessment)


@router.delete(
    "/assessments/{assessment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a saved privacy assessment",
)
def delete_assessment(
    assessment_id: str,
    db: Session = Depends(get_db),
) -> Response:
    """Permanently delete a saved assessment record by its identifier."""
    try:
        deleted = delete_assessment_by_id(db, assessment_id)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to delete assessment at this time.",
        )
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment not found.",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/assessments/{assessment_id}/normalize",
    response_model=NormalizedAssessmentResponseSchema,
    summary="Normalize a saved privacy assessment",
)
def normalize_assessment(
    assessment_id: str,
    db: Session = Depends(get_db),
) -> NormalizedAssessmentResponseSchema:
    """Retrieve a saved assessment and return its normalized feature representation."""
    assessment = get_assessment_by_id(db, assessment_id)
    if assessment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment not found.",
        )
    try:
        normalized = normalize_assessment_responses(
            assessment.responses,
            assessment_id=assessment.id,
        )
        return NormalizedAssessmentResponseSchema(**normalized)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to normalize assessment at this time.",
        )


@router.post(
    "/assessments/{assessment_id}/score",
    response_model=ScoringResponseSchema,
    summary="Calculate risk score for a saved privacy assessment",
)
def score_assessment(
    assessment_id: str,
    db: Session = Depends(get_db),
) -> ScoringResponseSchema:
    """Retrieve a saved assessment, normalize its responses, and calculate risk scores."""
    assessment = get_assessment_by_id(db, assessment_id)
    if assessment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment not found.",
        )
    try:
        normalized = normalize_assessment_responses(
            assessment.responses,
            assessment_id=assessment.id,
        )
        scored = calculate_assessment_risk(normalized)
        return ScoringResponseSchema(**scored)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to score assessment at this time.",
        )


@router.post(
    "/assessments/{assessment_id}/recommendations",
    response_model=RecommendationsResponseSchema,
    summary="Generate prioritized privacy recommendations for a saved assessment",
)
def get_assessment_recommendations(
    assessment_id: str,
    db: Session = Depends(get_db),
) -> RecommendationsResponseSchema:
    """Retrieve a saved assessment, normalize and score it, and return recommendations."""
    assessment = get_assessment_by_id(db, assessment_id)
    if assessment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment not found.",
        )
    try:
        normalized = normalize_assessment_responses(
            assessment.responses,
            assessment_id=assessment.id,
        )
        scored = calculate_assessment_risk(normalized)
        recs = generate_recommendations(normalized, scored)
        return RecommendationsResponseSchema(**recs)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate recommendations at this time.",
        )


@router.get(
    "/assessments/{assessment_id}/report/pdf",
    summary="Download PDF report for a saved privacy assessment",
)
def download_pdf_report(
    assessment_id: str,
    db: Session = Depends(get_db),
) -> Response:
    """Generate and return a downloadable PDF report for an existing assessment."""
    assessment = get_assessment_by_id(db, assessment_id)
    if assessment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment not found.",
        )
    try:
        normalized = normalize_assessment_responses(
            assessment.responses,
            assessment_id=assessment.id,
        )
        scored = calculate_assessment_risk(normalized)
        recs = generate_recommendations(normalized, scored)
        pdf_bytes = build_pdf_report(
            assessment_id=assessment.id,
            created_at=assessment.created_at,
            normalized=normalized,
            scoring=scored,
            recommendations_data=recs,
        )
        filename = f"privacy_assessment_{assessment.id}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
            },
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate PDF report at this time.",
        )


@router.get(
    "/assessments/{assessment_id}/report/json",
    summary="Download JSON report for a saved privacy assessment",
)
def download_json_report(
    assessment_id: str,
    db: Session = Depends(get_db),
) -> Response:
    """Generate and return a downloadable JSON report for an existing assessment."""
    assessment = get_assessment_by_id(db, assessment_id)
    if assessment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment not found.",
        )
    try:
        normalized = normalize_assessment_responses(
            assessment.responses,
            assessment_id=assessment.id,
        )
        scored = calculate_assessment_risk(normalized)
        recs = generate_recommendations(normalized, scored)
        report_payload = build_json_report(
            assessment_id=assessment.id,
            created_at=assessment.created_at,
            original_responses=assessment.responses,
            normalized=normalized,
            scoring=scored,
            recommendations_data=recs,
        )
        filename = f"privacy_assessment_{assessment.id}.json"
        return Response(
            content=json.dumps(report_payload, indent=2),
            media_type="application/json",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
            },
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate JSON report at this time.",
        )
