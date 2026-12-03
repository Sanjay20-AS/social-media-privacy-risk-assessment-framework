from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.session import get_db

router = APIRouter(tags=["health"])


@router.get("/health", summary="Health check")
def health_check(db: Session = Depends(get_db)) -> JSONResponse:
    """Confirm backend API availability and SQLite database connectivity."""
    settings = get_settings()
    try:
        db.execute(text("SELECT 1"))
        db_status = "connected"
        http_status = status.HTTP_200_OK
    except Exception:
        db_status = "unavailable"
        http_status = status.HTTP_503_SERVICE_UNAVAILABLE

    return JSONResponse(
        status_code=http_status,
        content={
            "status": "ok" if db_status == "connected" else "degraded",
            "service": settings.app_name,
            "environment": settings.environment,
            "database": db_status,
        },
    )
