"""Analysis service orchestrating per-request provider selection and shared grounding."""

import contextlib
import inspect
import logging
import time
from app.core.config import DEFAULT_PROVIDER, Settings, get_settings
from app.core.logging import get_logger, log_event
from app.schemas.response import AnalyzeResponse, ProviderAvailability, ScopeCompareResponse
from app.services.grounding_validator import validate_and_normalize_draft
from app.services.providers.base import (
    BaseAnalysisProvider,
    EvidenceValidationError,
    ProviderExecutionError,
    ProviderQuotaError,
    StructuredOutputParseError,
    build_grounding_retry_feedback,
)
from app.services.providers.gemini_provider import GeminiAnalysisProvider
from app.services.providers.mock_provider import MockAnalysisProvider
from app.services.providers.provider_factory import create_analysis_provider
from app.services.rate_limiter import GeminiTrafficGuard, get_gemini_traffic_guard
from app.services.scope_service import (
    generate_mock_scope_comparison,
    validate_and_normalize_scope_draft,
)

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

    async def _run_guarded_provider_call(
        self,
        provider: BaseAnalysisProvider,
        started_at: float,
        coro_factory,
        use_guard: bool = True,
    ):
        """Execute provider invocation with traffic guard and unified structured error logging."""
        try:
            if provider.is_mock or not use_guard:
                return await coro_factory()
            guard = self._get_traffic_guard()
            async with guard.limit():
                return await coro_factory()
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

    @staticmethod
    def _supports_grounding_feedback(provider: BaseAnalysisProvider) -> bool:
        try:
            params = inspect.signature(provider.generate_draft).parameters
            return "grounding_feedback" in params
        except (TypeError, ValueError):
            return False

    async def analyze_request(
        self,
        request_text: str,
        provider_name: str = DEFAULT_PROVIDER,
        input_language: str = "auto",
        output_language: str = "en",
        project_type: str = "auto",
    ) -> AnalyzeResponse:
        """Analyze a client request with one bounded grounding-correction retry for live AI."""
        started_at = time.perf_counter()
        provider = self._resolve_provider(provider_name)
        provider.validate_config()

        def _call_provider_draft(feedback: str | None = None):
            if (
                feedback is None
                and input_language == "auto"
                and output_language == "en"
                and project_type == "auto"
            ):
                return provider.generate_draft(request_text)
            if feedback is None:
                return provider.generate_draft(
                    request_text,
                    input_language=input_language,
                    output_language=output_language,
                    project_type=project_type,
                )
            return provider.generate_draft(
                request_text,
                input_language=input_language,
                output_language=output_language,
                project_type=project_type,
                grounding_feedback=feedback,
            )

        async with contextlib.AsyncExitStack() as stack:
            if not provider.is_mock:
                guard = self._get_traffic_guard()
                try:
                    await stack.enter_async_context(guard.limit())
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

            draft = await self._run_guarded_provider_call(
                provider,
                started_at,
                lambda: _call_provider_draft(None),
                use_guard=False,
            )

            retry_attempted = False
            try:
                result = validate_and_normalize_draft(
                    draft=draft,
                    original_request=request_text,
                    provider_name=provider.provider_name,
                    is_mock=provider.is_mock,
                    input_language=input_language,
                    output_language=output_language,
                    project_type=project_type,
                )
            except EvidenceValidationError as first_exc:
                if provider.is_mock or not self._supports_grounding_feedback(provider):
                    duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
                    log_event(
                        logger,
                        logging.WARNING,
                        "analysis_grounding_failed",
                        provider=provider.provider_name,
                        model=provider.model_name,
                        duration_ms=duration_ms,
                        error_category="evidence_validation_error",
                        error_message=str(first_exc),
                        retry_attempted=False,
                    )
                    raise

                retry_attempted = True
                log_event(
                    logger,
                    logging.WARNING,
                    "analysis_grounding_retry_started",
                    provider=provider.provider_name,
                    model=provider.model_name,
                    duration_ms=round((time.perf_counter() - started_at) * 1000, 2),
                    error_category="evidence_validation_error",
                    error_message=str(first_exc),
                    attempt=2,
                )

                feedback = build_grounding_retry_feedback(str(first_exc))
                retry_draft = await self._run_guarded_provider_call(
                    provider,
                    started_at,
                    lambda: _call_provider_draft(feedback),
                    use_guard=False,
                )

                try:
                    result = validate_and_normalize_draft(
                        draft=retry_draft,
                        original_request=request_text,
                        provider_name=provider.provider_name,
                        is_mock=provider.is_mock,
                        input_language=input_language,
                        output_language=output_language,
                        project_type=project_type,
                    )
                    log_event(
                        logger,
                        logging.INFO,
                        "analysis_grounding_retry_succeeded",
                        provider=provider.provider_name,
                        model=provider.model_name,
                        duration_ms=round((time.perf_counter() - started_at) * 1000, 2),
                    )
                except EvidenceValidationError as retry_exc:
                    duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
                    log_event(
                        logger,
                        logging.WARNING,
                        "analysis_grounding_failed",
                        provider=provider.provider_name,
                        model=provider.model_name,
                        duration_ms=duration_ms,
                        error_category="evidence_validation_error",
                        error_message=str(retry_exc),
                        retry_attempted=True,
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
            retry_attempted=retry_attempted,
            confirmed_count=len(result.confirmed_requirements),
            unclear_count=len(result.unclear_requirements),
            missing_count=len(result.missing_information),
            selected_template=(
                result.template_analysis.selected_template
                if result.template_analysis
                else None
            ),
        )
        return result

    async def compare_scope(
        self,
        original_request: str,
        updated_request: str,
        provider_name: str = DEFAULT_PROVIDER,
        original_brief: dict[str, str] | None = None,
        input_language: str = "auto",
        output_language: str = "en",
    ) -> ScopeCompareResponse:
        """Compare original and updated client requests for grounded scope changes."""
        started_at = time.perf_counter()
        provider = self._resolve_provider(provider_name)
        provider.validate_config()

        # Identical requests yield an immediate deterministic zero-change response
        # without unnecessary external AI quota usage.
        if " ".join(original_request.split()) == " ".join(updated_request.split()):
            draft = generate_mock_scope_comparison(
                original_request=original_request,
                updated_request=updated_request,
                original_brief=original_brief,
            )
        else:
            draft = await self._run_guarded_provider_call(
                provider,
                started_at,
                lambda: provider.generate_scope_draft(
                    original_request=original_request,
                    updated_request=updated_request,
                    original_brief=original_brief,
                    input_language=input_language,
                    output_language=output_language,
                ),
            )

        try:
            result = validate_and_normalize_scope_draft(
                draft=draft,
                original_request=original_request,
                updated_request=updated_request,
                provider_name=provider.provider_name,
                is_mock=provider.is_mock,
                input_language=input_language,
                output_language=output_language,
            )
        except EvidenceValidationError as exc:
            duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
            log_event(
                logger,
                logging.WARNING,
                "scope_grounding_failed",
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
            "scope_comparison_completed",
            provider=provider.provider_name,
            model=provider.model_name,
            duration_ms=duration_ms,
            added_count=result.summary.added_count,
            modified_count=result.summary.modified_count,
            removed_count=result.summary.removed_count,
            uncertain_count=result.summary.uncertain_count,
        )
        return result
