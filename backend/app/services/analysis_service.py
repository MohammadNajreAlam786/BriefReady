"""Analysis service orchestrating per-request provider selection and shared grounding."""

import logging
import time
from app.core.config import DEFAULT_PROVIDER, Settings, get_settings
from app.core.logging import get_logger, log_event
from app.schemas.response import AnalyzeResponse, ProviderAvailability
from app.services.grounding_validator import validate_and_normalize_draft
from app.services.providers.base import (
    BaseAnalysisProvider,
    EvidenceValidationError,
    ProviderExecutionError,
    ProviderQuotaError,
    StructuredOutputParseError,
)
from app.services.providers.gemini_provider import GeminiAnalysisProvider
from app.services.providers.mock_provider import MockAnalysisProvider
from app.services.providers.provider_factory import create_analysis_provider
from app.services.rate_limiter import GeminiTrafficGuard, get_gemini_traffic_guard

logger = get_logger("briefready.analysis_service")


class AnalysisService:
    """Coordinates requirement analysis using the provider requested by the client."""

    def __init__(
        self,
        settings: Settings | None = None,
        provider: BaseAnalysisProvider | None = None,
        traffic_guard: GeminiTrafficGuard | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self._explicit_provider = provider
        self._traffic_guard = traffic_guard

    def _resolve_provider(self, provider_name: str | None) -> BaseAnalysisProvider:
        if self._explicit_provider is not None:
            return self._explicit_provider
        return create_analysis_provider(provider_name, self.settings)

    def _get_traffic_guard(self) -> GeminiTrafficGuard:
        if self._traffic_guard is not None:
            return self._traffic_guard
        return get_gemini_traffic_guard(
            max_concurrent=self.settings.gemini_max_concurrent_requests,
            max_requests=self.settings.gemini_rate_limit_requests,
            window_seconds=self.settings.gemini_rate_limit_window_seconds,
        )

    def get_provider_health(self) -> dict[str, object]:
        """Return secret-free provider availability for Mock and Gemini."""
        mock_provider = MockAnalysisProvider()
        gemini_provider = GeminiAnalysisProvider(settings=self.settings)
        gemini_configured = gemini_provider.is_configured()

        providers = {
            "mock": ProviderAvailability(
                available=True,
                configured=True,
                status=mock_provider.configuration_status(),
                label="Mock Analysis (Demo)",
                is_mock=True,
            ),
            "gemini": ProviderAvailability(
                available=gemini_configured,
                configured=gemini_configured,
                status="configured" if gemini_configured else "unavailable",
                label="Google Gemini (Live AI)",
                is_mock=False,
            ),
        }

        return {
            "default_provider": DEFAULT_PROVIDER,
            "selected_provider": DEFAULT_PROVIDER,
            "provider_configured": True,
            "provider_status": "available",
            "analysis_mode": "mock_stage_1",
            "ai_provider_configured": gemini_configured,
            "providers": providers,
        }

    async def analyze_request(
        self,
        request_text: str,
        provider_name: str = DEFAULT_PROVIDER,
    ) -> AnalyzeResponse:
        """Analyze a client request using the explicitly selected provider."""
        started_at = time.perf_counter()
        provider = self._resolve_provider(provider_name)
        provider.validate_config()

        try:
            if provider.is_mock:
                draft = await provider.generate_draft(request_text)
            else:
                guard = self._get_traffic_guard()
                async with guard.limit():
                    draft = await provider.generate_draft(request_text)
        except ProviderQuotaError as exc:
            duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
            log_event(
                logger,
                logging.WARNING,
                "analysis_quota_or_rate_limited",
                provider=provider.provider_name,
                model=provider.model_name,
                duration_ms=duration_ms,
                error_category="provider_quota_error",
                error_message=str(exc),
            )
            raise
        except StructuredOutputParseError as exc:
            duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
            log_event(
                logger,
                logging.ERROR,
                "analysis_structured_output_failed",
                provider=provider.provider_name,
                model=provider.model_name,
                duration_ms=duration_ms,
                error_category="structured_output_parse_error",
                error_message=str(exc),
            )
            raise
        except ProviderExecutionError as exc:
            duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
            log_event(
                logger,
                logging.ERROR,
                "analysis_provider_failed",
                provider=provider.provider_name,
                model=provider.model_name,
                duration_ms=duration_ms,
                error_category="provider_api_error",
                error_message=str(exc),
            )
            raise

        try:
            result = validate_and_normalize_draft(
                draft=draft,
                original_request=request_text,
                provider_name=provider.provider_name,
                is_mock=provider.is_mock,
            )
        except EvidenceValidationError as exc:
            duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
            log_event(
                logger,
                logging.WARNING,
                "analysis_grounding_failed",
                provider=provider.provider_name,
                model=provider.model_name,
                duration_ms=duration_ms,
                error_category="evidence_validation_error",
                error_message=str(exc),
            )
            raise

        duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
        log_event(
            logger,
            logging.INFO,
            "analysis_completed",
            provider=provider.provider_name,
            model=provider.model_name,
            duration_ms=duration_ms,
            confirmed_count=len(result.confirmed_requirements),
            unclear_count=len(result.unclear_requirements),
            missing_count=len(result.missing_information),
        )
        return result
