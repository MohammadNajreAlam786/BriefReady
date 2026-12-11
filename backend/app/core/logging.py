"""Safe structured logging utilities for BriefReady backend.

All logged fields and error messages pass through credential redaction so API keys,
authorization headers, and sensitive environment variables are never emitted.
"""

import json
import logging
import re
from datetime import datetime, timezone
from typing import Any

SENSITIVE_FIELD_NAMES = {
    "api_key",
    "apikey",
    "gemini_api_key",
    "authorization",
    "x-goog-api-key",
    "x_goog_api_key",
    "token",
    "secret",
    "password",
    "credentials",
    "headers",
}

SECRET_VALUE_PATTERNS = (
    re.compile(r"\bAIza[A-Za-z0-9_-]{8,}\b"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._-]{6,}"),
    re.compile(r"(?i)(api[_-]?key|authorization|x-goog-api-key)\s*[:=]\s*\S+"),
)


def configure_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure and return the BriefReady application logger."""
    logger = logging.getLogger("briefready")
    logger.setLevel(level)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
    logger.propagate = True
    return logger


def get_logger(name: str = "briefready") -> logging.Logger:
    """Return a child or root BriefReady logger."""
    configure_logging()
    return logging.getLogger(name)


def sanitize_text(value: object, max_length: int = 400) -> str:
    """Redact credential-like patterns from any logged string and bound length."""
    text = str(value or "").strip()
    for pattern in SECRET_VALUE_PATTERNS:
        text = pattern.sub("[REDACTED]", text)
    if len(text) > max_length:
        return text[:max_length] + "..."
    return text


def sanitize_fields(fields: dict[str, Any]) -> dict[str, Any]:
    """Sanitize structured log fields, redacting sensitive keys and secret patterns."""
    cleaned: dict[str, Any] = {}
    for key, value in fields.items():
        if key.lower() in SENSITIVE_FIELD_NAMES:
            cleaned[key] = "[REDACTED]"
        elif isinstance(value, (int, float, bool)) or value is None:
            cleaned[key] = value
        elif isinstance(value, list):
            cleaned[key] = [sanitize_text(item, max_length=120) for item in value[:10]]
        else:
            cleaned[key] = sanitize_text(value)
    return cleaned


def log_event(
    logger: logging.Logger,
    level: int,
    event: str,
    **fields: Any,
) -> None:
    """Emit a single-line JSON structured log entry without secrets."""
    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": event,
        **sanitize_fields(fields),
    }
    logger.log(level, json.dumps(payload, default=str))
