"""Request validation schemas for BriefReady API."""

from typing import Literal
from pydantic import BaseModel, Field, field_validator
from app.core.config import DEFAULT_PROVIDER, get_settings


def _clean_text(value: str, field_label: str) -> str:
    settings = get_settings()
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_label} cannot be empty.")
    if len(cleaned) < settings.min_request_length:
        raise ValueError(
            f"{field_label} must be at least {settings.min_request_length} characters long."
        )
    if len(cleaned) > settings.max_request_length:
        raise ValueError(
            f"{field_label} exceeds maximum length of {settings.max_request_length} characters."
        )
    return cleaned


class AnalyzeRequest(BaseModel):
    """Payload for analyzing an unstructured client project request."""

    request_text: str = Field(
        ...,
        description="Raw client project request text pasted by the user.",
        examples=["Build a modern website quickly with an attractive design and contact form."],
    )
    provider: Literal["mock", "gemini"] = Field(
        default=DEFAULT_PROVIDER,
        description="Selected analysis provider ('mock' or 'gemini'). Defaults to 'mock'.",
    )
    input_language: Literal["auto", "en", "hi", "te", "es", "fr"] = Field(
        default="auto",
        description="Input language code or 'auto' for automatic detection.",
    )
    output_language: Literal["en", "original", "hi", "te", "es", "fr"] = Field(
        default="en",
        description="Output language ('en', 'original', or explicit language code).",
    )
    project_type: Literal["auto", "website", "mobile", "ecommerce", "ai_ml"] = Field(
        default="auto",
        description="Project brief template category or 'auto' for automatic suggestion.",
    )

    @field_validator("provider", "input_language", "output_language", "project_type", mode="before")
    @classmethod
    def normalize_enum_str(cls, value: object) -> object:
        """Normalize string enum fields while rejecting unsupported or null values."""
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator("request_text")
    @classmethod
    def validate_request_text(cls, value: str) -> str:
        """Ensure request text is non-empty and within configured length bounds."""
        return _clean_text(value, "Project request")


class ScopeCompareRequest(BaseModel):
    """Payload for comparing an original client request against an updated request."""

    original_request: str = Field(
        ...,
        description="Original client project request text.",
    )
    updated_request: str = Field(
        ...,
        description="Updated client project request text.",
    )
    provider: Literal["mock", "gemini"] = Field(
        default=DEFAULT_PROVIDER,
        description="Selected analysis provider ('mock' or 'gemini'). Defaults to 'mock'.",
    )
    original_brief: dict[str, str] | None = Field(
        default=None,
        description="Optional snapshot of previously generated brief fields.",
    )
    input_language: Literal["auto", "en", "hi", "te", "es", "fr"] = Field(
        default="auto",
        description="Input language code or 'auto' for automatic detection.",
    )
    output_language: Literal["en", "original", "hi", "te", "es", "fr"] = Field(
        default="en",
        description="Output language ('en', 'original', or explicit language code).",
    )

    @field_validator("provider", "input_language", "output_language", mode="before")
    @classmethod
    def normalize_enum_str(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator("original_request")
    @classmethod
    def validate_original_request(cls, value: str) -> str:
        return _clean_text(value, "Original request")

    @field_validator("updated_request")
    @classmethod
    def validate_updated_request(cls, value: str) -> str:
        return _clean_text(value, "Updated request")
