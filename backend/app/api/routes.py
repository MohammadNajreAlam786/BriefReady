"""FastAPI route definitions for BriefReady."""

import logging
from fastapi import APIRouter, Depends, HTTPException, status
from app.core.config import Settings, get_settings
from app.core.logging import get_logger, log_event
from app.schemas.request import AnalyzeRequest, ScopeCompareRequest
from app.schemas.response import (
    AnalyzeResponse,
    HealthResponse,
    ScopeCompareResponse,
    TemplatesListResponse,
)
from app.services.analysis_service import AnalysisService
from app.services.template_registry import list_project_templates
from app.services.providers.base import (
    EvidenceValidationError,
    ProviderConfigurationError,
    ProviderExecutionError,
    ProviderQuotaError,
    StructuredOutputParseError,
)

router = APIRouter()
logger = get_logger("briefready.routes")


def get_analysis_service(
    settings: Settings = Depends(get_settings),
) -> AnalysisService:
    """Dependency injector for AnalysisService."""
    return AnalysisService(settings=settings)


@router.get("/", tags=["Info"])
def read_root(
    settings: Settings = Depends(get_settings),
    service: AnalysisService = Depends(get_analysis_service),
) -> dict:
    """Return root API metadata and available endpoints."""
    provider_health = service.get_provider_health()
    return {
        "service": settings.app_name,
        "product": "BriefReady",
        "team": "PromptForge",
        "stage": settings.app_stage,
        "version": settings.app_version,
        "analysis_mode": provider_health["analysis_mode"],
        "default_provider": provider_health["default_provider"],
        "selected_provider": provider_health["selected_provider"],
        "endpoints": {
            "health": "/api/health",
            "analyze": "/api/analyze",
            "scope_compare": "/api/scope/compare",
            "templates": "/api/templates",
            "docs": "/docs",
        },
    }


@router.get("/api/health", response_model=HealthResponse, tags=["Health"])
def health_check(
    settings: Settings = Depends(get_settings),
    service: AnalysisService = Depends(get_analysis_service),
) -> HealthResponse:
    """Return backend health and secret-free provider availability."""
    provider_health = service.get_provider_health()
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
        stage=settings.app_stage,
        analysis_mode=str(provider_health["analysis_mode"]),
        default_provider=str(provider_health["default_provider"]),
        ai_provider_configured=bool(provider_health["ai_provider_configured"]),
        selected_provider=str(provider_health["selected_provider"]),
        provider_configured=bool(provider_health["provider_configured"]),
        provider_status=str(provider_health["provider_status"]),
        providers=provider_health["providers"],
    )


def _translate_service_error(exc: Exception, fallback_detail: str) -> HTTPException:
    """Map service and validation domain exceptions cleanly into HTTP responses."""
    if isinstance(exc, ValueError):
        log_event(logger, logging.WARNING, "route_request_validation_error", error_message=str(exc))
        return HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))
    if isinstance(exc, ProviderConfigurationError):
        log_event(logger, logging.ERROR, "route_provider_configuration_error", error_message=str(exc))
        return HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))
    if isinstance(exc, ProviderQuotaError):
        log_event(logger, logging.WARNING, "route_provider_quota_error", error_message=str(exc))
        return HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=str(exc))
    if isinstance(exc, EvidenceValidationError):
        log_event(logger, logging.WARNING, "route_evidence_validation_error", error_message=str(exc))
        return HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Analysis output failed evidence grounding verification.",
        )
    if isinstance(exc, StructuredOutputParseError):
        log_event(logger, logging.ERROR, "route_structured_output_parse_error", error_message=str(exc))
        return HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))
    if isinstance(exc, ProviderExecutionError):
        log_event(logger, logging.ERROR, "route_provider_execution_error", error_message=str(exc))
        return HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))

    log_event(
        logger,
        logging.ERROR,
        "route_unexpected_error",
        error_type=type(exc).__name__,
        error_message=str(exc),
    )
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=fallback_detail,
    )


@router.get("/api/templates", response_model=TemplatesListResponse, tags=["Templates"])
def get_project_templates() -> TemplatesListResponse:
    """Return available project-specific brief templates."""
    return TemplatesListResponse(templates=list_project_templates())


@router.post("/api/analyze", response_model=AnalyzeResponse, tags=["Analysis"])
async def analyze_request(
    payload: AnalyzeRequest,
    service: AnalysisService = Depends(get_analysis_service),
) -> AnalyzeResponse:
    """Analyze a client project request using the client-selected provider."""
    try:
        return await service.analyze_request(
            payload.request_text,
            provider_name=payload.provider,
            input_language=payload.input_language,
            output_language=payload.output_language,
            project_type=payload.project_type,
        )
    except Exception as exc:
        raise _translate_service_error(exc, "Failed to process project request analysis.") from exc


@router.post("/api/scope/compare", response_model=ScopeCompareResponse, tags=["Scope"])
async def compare_scope_requests(
    payload: ScopeCompareRequest,
    service: AnalysisService = Depends(get_analysis_service),
) -> ScopeCompareResponse:
    """Compare original and updated requests to identify grounded scope changes."""
    try:
        return await service.compare_scope(
            original_request=payload.original_request,
            updated_request=payload.updated_request,
            provider_name=payload.provider,
            original_brief=payload.original_brief,
            input_language=payload.input_language,
            output_language=payload.output_language,
        )
    except Exception as exc:
        raise _translate_service_error(exc, "Failed to compare project scope requests.") from exc
