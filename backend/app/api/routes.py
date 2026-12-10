"""FastAPI route definitions for BriefReady."""

from fastapi import APIRouter, Depends, HTTPException, status
from app.core.config import Settings, get_settings
from app.schemas.request import AnalyzeRequest
from app.schemas.response import AnalyzeResponse, HealthResponse
from app.services.analysis_service import AnalysisService

router = APIRouter()


def get_analysis_service(
    settings: Settings = Depends(get_settings),
) -> AnalysisService:
    """Dependency injector for AnalysisService."""
    return AnalysisService(settings=settings)


@router.get("/", tags=["Info"])
def read_root(settings: Settings = Depends(get_settings)) -> dict:
    """Return root API metadata and available endpoints."""
    return {
        "service": settings.app_name,
        "product": "BriefReady",
        "team": "PromptForge",
        "stage": settings.app_stage,
        "version": settings.app_version,
        "analysis_mode": "mock_stage_1",
        "endpoints": {
            "health": "/api/health",
            "analyze": "/api/analyze",
            "docs": "/docs",
        },
    }


@router.get("/api/health", response_model=HealthResponse, tags=["Health"])
def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """Return backend health and Stage 1 configuration status."""
    ai_ready = bool(settings.openai_api_key or settings.gemini_api_key)
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
        stage=settings.app_stage,
        analysis_mode="mock_stage_1",
        ai_provider_configured=ai_ready,
    )


@router.post("/api/analyze", response_model=AnalyzeResponse, tags=["Analysis"])
def analyze_request(
    payload: AnalyzeRequest,
    service: AnalysisService = Depends(get_analysis_service),
) -> AnalyzeResponse:
    """Analyze a client project request using the Stage 1 mock analysis service."""
    try:
        return service.analyze_request(payload.request_text)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process project request analysis.",
        ) from exc
