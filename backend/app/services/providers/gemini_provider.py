"""Google Gemini analysis provider adapter using the official google-genai SDK."""

import asyncio
import logging
import time
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from pydantic import ValidationError
from app.core.config import Settings
from app.core.logging import get_logger, log_event
from app.schemas.analysis_draft import AnalysisDraft, ScopeCompareDraft
from app.services.language_service import detect_language, resolve_output_language
from app.services.template_registry import TEMPLATE_DEFINITIONS, suggest_project_template
from app.services.providers.base import (
    BaseAnalysisProvider,
    ProviderConfigurationError,
    ProviderExecutionError,
    ProviderQuotaError,
    StructuredOutputParseError,
    build_scope_system_prompt,
    build_scope_user_prompt,
    build_system_prompt,
    build_user_prompt,
)

logger = get_logger("briefready.providers.gemini")

BLOCKED_FINISH_REASONS = {
    "SAFETY",
    "RECITATION",
    "BLOCKLIST",
    "PROHIBITED_CONTENT",
    "SPII",
    "MODEL_ARMOR",
    "LANGUAGE",
}


class GeminiAnalysisProvider(BaseAnalysisProvider):
    """Adapter for Google Gemini structured-output analysis via google-genai."""

    provider_name = "gemini"
    is_mock = False

    def __init__(
        self,
        settings: Settings,
        client: genai.Client | None = None,
    ) -> None:
        self.settings = settings
        self._client = client

    @property
    def model_name(self) -> str:
        return self.settings.gemini_model or "unconfigured"

    def is_configured(self) -> bool:
        return bool(self.settings.gemini_api_key and self.settings.gemini_model)

    def configuration_status(self) -> str:
        if not self.settings.gemini_api_key:
            return "missing_api_key"
        if not self.settings.gemini_model:
            return "missing_model"
        return "configured"

    def validate_config(self) -> None:
        if not self.settings.gemini_api_key:
            raise ProviderConfigurationError(
                "Gemini provider is selected, but GEMINI_API_KEY is not configured."
            )
        if not self.settings.gemini_model:
            raise ProviderConfigurationError(
                "Gemini provider is selected, but GEMINI_MODEL is not configured."
            )

    def _get_client(self) -> genai.Client:
        if self._client is not None:
            return self._client
        timeout_ms = max(int(self.settings.ai_timeout_seconds * 1000), 1000)
        return genai.Client(
            api_key=self.settings.gemini_api_key,
            http_options=types.HttpOptions(
                timeout=timeout_ms,
                retry_options=types.HttpRetryOptions(
                    attempts=2,
                    initial_delay=0.5,
                    max_delay=1.5,
                    http_status_codes=[503],
                ),
            ),
        )

    @staticmethod
    def _normalize_enum_name(value: object) -> str:
        if value is None:
            return ""
        name = getattr(value, "name", None)
        if isinstance(name, str):
            return name.upper()
        return str(value).split(".")[-1].upper()

    @staticmethod
    def _extract_validation_fields(exc: ValidationError) -> list[str]:
        fields: list[str] = []
        for err in exc.errors()[:10]:
            loc = ".".join(str(part) for part in err.get("loc", ())) or "root"
            err_type = err.get("type", "validation_error")
            fields.append(f"{loc}:{err_type}")
        return fields

    async def generate_draft(
        self,
        request_text: str,
        input_language: str = "auto",
        output_language: str = "en",
        project_type: str = "auto",
        grounding_feedback: str | None = None,
    ) -> AnalysisDraft:
        """Call Gemini API asynchronously with Pydantic structured output."""
        lang_info = detect_language(request_text, requested_input=input_language)
        _, output_lang_name = resolve_output_language(
            output_language, str(lang_info["detected_language"])
        )
        if project_type == "auto":
            selected_category, _ = suggest_project_template(request_text)
        else:
            selected_category = (
                project_type if project_type in TEMPLATE_DEFINITIONS else "website"
            )
        tpl = TEMPLATE_DEFINITIONS[selected_category]

        system_instruction = build_system_prompt(
            output_language_name=output_lang_name,
            template_label=str(tpl["label"]),
            template_fields=list(tpl["fields"]),  # type: ignore[arg-type]
        )
        return await self._call_gemini_structured(
            schema_cls=AnalysisDraft,
            system_instruction=system_instruction,
            user_prompt=build_user_prompt(
                request_text, grounding_feedback=grounding_feedback
            ),
            request_length=len(request_text),
        )

    async def generate_scope_draft(
        self,
        original_request: str,
        updated_request: str,
        original_brief: dict[str, str] | None = None,
        input_language: str = "auto",
        output_language: str = "en",
    ) -> ScopeCompareDraft:
        """Call Gemini API asynchronously for grounded scope-change detection."""
        lang_info = detect_language(updated_request, requested_input=input_language)
        _, output_lang_name = resolve_output_language(
            output_language, str(lang_info["detected_language"])
        )
        return await self._call_gemini_structured(
            schema_cls=ScopeCompareDraft,
            system_instruction=build_scope_system_prompt(output_lang_name),
            user_prompt=build_scope_user_prompt(
                original_request=original_request,
                updated_request=updated_request,
                original_brief=original_brief,
            ),
            request_length=len(original_request) + len(updated_request),
        )

    async def _call_gemini_structured(
        self,
        schema_cls: type[AnalysisDraft] | type[ScopeCompareDraft],
        system_instruction: str,
        user_prompt: str,
        request_length: int,
    ):
        """Execute a structured JSON Gemini request and validate against `schema_cls`."""
        self.validate_config()
        client = self._get_client()
        started_at = time.perf_counter()

        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0,
            response_mime_type="application/json",
            response_schema=schema_cls,
        )

        log_event(
            logger,
            logging.INFO,
            "gemini_request_started",
            provider=self.provider_name,
            model=self.settings.gemini_model,
            timeout_seconds=self.settings.ai_timeout_seconds,
            request_length=request_length,
        )

        try:
            response = await asyncio.wait_for(
                client.aio.models.generate_content(
                    model=self.settings.gemini_model,
                    contents=user_prompt,
                    config=config,
                ),
                timeout=self.settings.ai_timeout_seconds,
            )
        except (asyncio.TimeoutError, TimeoutError) as exc:
            duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
            log_event(
                logger,
                logging.ERROR,
                "gemini_request_timeout",
                provider=self.provider_name,
                model=self.settings.gemini_model,
                timeout_seconds=self.settings.ai_timeout_seconds,
                duration_ms=duration_ms,
            )
            raise ProviderExecutionError(
                "Gemini analysis request timed out. Please try again."
            ) from exc
        except genai_errors.APIError as exc:
            duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
            code = getattr(exc, "code", None)
            api_status = getattr(exc, "status", None)
            api_message = getattr(exc, "message", None) or str(exc)

            log_event(
                logger,
                logging.ERROR,
                "gemini_api_error",
                provider=self.provider_name,
                model=self.settings.gemini_model,
                http_status=code,
                api_status=api_status,
                provider_error_message=api_message,
                duration_ms=duration_ms,
            )

            if code in (401, 403):
                raise ProviderExecutionError(
                    "Gemini authentication failed. Check the configured API key on the server."
                ) from exc
            if code == 429:
                raise ProviderQuotaError(
                    "Gemini free-tier quota or rate limit exceeded. Please try again later or switch to Mock Analysis."
                ) from exc
            if code == 503:
                raise ProviderExecutionError(
                    "Gemini service is temporarily unavailable. Please try again later."
                ) from exc
            if code == 504:
                raise ProviderExecutionError(
                    "Gemini analysis request timed out upstream. Please try again."
                ) from exc
            if code is not None and code >= 500:
                raise ProviderExecutionError(
                    "Gemini returned a server error. Please try again later."
                ) from exc
            raise ProviderExecutionError(
                f"Gemini API returned an error response (status {code or 'unknown'})."
            ) from exc
        except OSError as exc:
            duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
            log_event(
                logger,
                logging.ERROR,
                "gemini_network_error",
                provider=self.provider_name,
                model=self.settings.gemini_model,
                error_type=type(exc).__name__,
                duration_ms=duration_ms,
            )
            raise ProviderExecutionError(
                "Unable to connect to Gemini due to a network failure."
            ) from exc
        except Exception as exc:
            duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
            log_event(
                logger,
                logging.ERROR,
                "gemini_unexpected_sdk_error",
                provider=self.provider_name,
                model=self.settings.gemini_model,
                error_type=type(exc).__name__,
                provider_error_message=str(exc),
                duration_ms=duration_ms,
            )
            raise ProviderExecutionError(
                "Gemini request failed unexpectedly while generating analysis."
            ) from exc

        duration_ms = round((time.perf_counter() - started_at) * 1000, 2)

        prompt_feedback = getattr(response, "prompt_feedback", None)
        block_reason = getattr(prompt_feedback, "block_reason", None)
        normalized_block = self._normalize_enum_name(block_reason)
        if normalized_block not in ("", "BLOCKED_REASON_UNSPECIFIED"):
            log_event(
                logger,
                logging.WARNING,
                "gemini_prompt_blocked",
                provider=self.provider_name,
                model=self.settings.gemini_model,
                block_reason=normalized_block,
                duration_ms=duration_ms,
            )
            raise ProviderExecutionError(
                "Gemini blocked the analysis request due to safety policies."
            )

        candidates = getattr(response, "candidates", None) or []
        if candidates:
            finish_reason = self._normalize_enum_name(
                getattr(candidates[0], "finish_reason", None)
            )
            if finish_reason in BLOCKED_FINISH_REASONS:
                log_event(
                    logger,
                    logging.WARNING,
                    "gemini_response_blocked",
                    provider=self.provider_name,
                    model=self.settings.gemini_model,
                    finish_reason=finish_reason,
                    duration_ms=duration_ms,
                )
                raise ProviderExecutionError(
                    "Gemini refused or blocked the generated analysis response."
                )
            if finish_reason and finish_reason not in ("STOP", "FINISH_REASON_UNSPECIFIED"):
                log_event(
                    logger,
                    logging.WARNING,
                    "gemini_response_incomplete",
                    provider=self.provider_name,
                    model=self.settings.gemini_model,
                    finish_reason=finish_reason,
                    duration_ms=duration_ms,
                )
                raise ProviderExecutionError(
                    f"Gemini returned an incomplete response (finish reason: {finish_reason})."
                )

        parsed = getattr(response, "parsed", None)
        if parsed is not None:
            try:
                draft = (
                    parsed
                    if isinstance(parsed, schema_cls)
                    else schema_cls.model_validate(parsed)
                )
                log_event(
                    logger,
                    logging.INFO,
                    "gemini_request_succeeded",
                    provider=self.provider_name,
                    model=self.settings.gemini_model,
                    duration_ms=duration_ms,
                    used_parsed_field=True,
                )
                return draft
            except ValidationError as exc:
                log_event(
                    logger,
                    logging.ERROR,
                    "gemini_pydantic_validation_failed",
                    provider=self.provider_name,
                    model=self.settings.gemini_model,
                    source="response.parsed",
                    validation_error_count=len(exc.errors()),
                    validation_fields=self._extract_validation_fields(exc),
                    duration_ms=duration_ms,
                )
                raise StructuredOutputParseError(
                    "Gemini returned structured output that failed schema validation."
                ) from exc

        raw_text = getattr(response, "text", None)
        if not raw_text or not str(raw_text).strip():
            log_event(
                logger,
                logging.ERROR,
                "gemini_empty_structured_output",
                provider=self.provider_name,
                model=self.settings.gemini_model,
                duration_ms=duration_ms,
            )
            raise StructuredOutputParseError(
                "Gemini returned no structured analysis output."
            )

        try:
            draft = schema_cls.model_validate_json(raw_text)
            log_event(
                logger,
                logging.INFO,
                "gemini_request_succeeded",
                provider=self.provider_name,
                model=self.settings.gemini_model,
                duration_ms=duration_ms,
                used_parsed_field=False,
            )
            return draft
        except ValidationError as exc:
            error_types = {err.get("type", "") for err in exc.errors()}
            is_json_error = any("json" in etype for etype in error_types)
            event_name = (
                "gemini_structured_json_parse_failed"
                if is_json_error
                else "gemini_pydantic_validation_failed"
            )
            log_event(
                logger,
                logging.ERROR,
                event_name,
                provider=self.provider_name,
                model=self.settings.gemini_model,
                source="response.text",
                validation_error_count=len(exc.errors()),
                validation_fields=self._extract_validation_fields(exc),
                duration_ms=duration_ms,
            )
            raise StructuredOutputParseError(
                "Gemini returned invalid structured JSON output."
                if is_json_error
                else "Gemini returned structured output that failed schema validation."
            ) from exc
