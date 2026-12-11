"""Request validation schemas for BriefReady API."""

from typing import Literal
from pydantic import BaseModel, Field, field_validator
from app.core.config import DEFAULT_PROVIDER, get_settings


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

    @field_validator("provider", mode="before")
    @classmethod
    def normalize_provider(cls, value: object) -> object:
        """Normalize provider strings while rejecting unsupported or null values."""
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator("request_text")
    @classmethod
    def validate_request_text(cls, value: str) -> str:
        """Ensure request text is non-empty and within configured length bounds."""
        settings = get_settings()
        cleaned = value.strip()

        if not cleaned:
            raise ValueError("Project request text cannot be empty.")

        if len(cleaned) < settings.min_request_length:
            raise ValueError(
                f"Project request must be at least {settings.min_request_length} characters long."
            )

        if len(cleaned) > settings.max_request_length:
            raise ValueError(
                f"Project request exceeds maximum length of {settings.max_request_length} characters."
            )

        return cleaned
