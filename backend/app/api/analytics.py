from fastapi import APIRouter

from app.schemas.assessment import SyntheticAnalyticsResponseSchema
from app.services.analytics_service import get_synthetic_analytics

router = APIRouter(tags=["analytics"])


@router.get(
    "/analytics/synthetic",
    response_model=SyntheticAnalyticsResponseSchema,
    summary="Get synthetic demonstration analytics",
)
def read_synthetic_analytics() -> SyntheticAnalyticsResponseSchema:
    """Return fixed, explicitly labelled synthetic demonstration analytics."""
    return SyntheticAnalyticsResponseSchema(**get_synthetic_analytics())
