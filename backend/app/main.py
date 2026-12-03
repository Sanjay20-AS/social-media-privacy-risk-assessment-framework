from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.analytics import router as analytics_router
from app.api.assessments import router as assessments_router
from app.api.health import router as health_router
from app.core.config import get_settings
from app.database.session import Base, engine
from app.models.assessment import Assessment  # noqa: F401

Base.metadata.create_all(bind=engine)

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Defensive educational self-assessment framework for social media privacy risks.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(assessments_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
