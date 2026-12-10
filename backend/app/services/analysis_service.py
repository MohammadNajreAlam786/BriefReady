"""Analysis service abstraction.

In Stage 1, all analysis requests are routed to the temporary deterministic
mock_analysis module. In Stage 2, an LLM provider (OpenAI or Google Gemini)
can implement the same interface without changing API routes or frontend code.
"""

from typing import Protocol
from app.core.config import Settings, get_settings
from app.schemas.response import AnalyzeResponse
from app.services.mock_analysis import generate_mock_analysis


class AnalysisProvider(Protocol):
    """Protocol for Stage 1 mock and Stage 2 AI analysis providers."""

    def analyze(self, request_text: str) -> AnalyzeResponse:
        """Analyze raw client request text into a structured project brief."""
        ...


class MockAnalysisProvider:
    """Stage 1 temporary mock provider for frontend/backend integration."""

    def analyze(self, request_text: str) -> AnalyzeResponse:
        return generate_mock_analysis(request_text)


class AnalysisService:
    """Coordinates requirement analysis using the configured provider."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.provider: AnalysisProvider = self._resolve_provider()

    def _resolve_provider(self) -> AnalysisProvider:
        # Stage 1 intentionally uses the mock provider regardless of future provider flags.
        # Stage 2 will add OpenAI / Google Gemini providers here.
        return MockAnalysisProvider()

    def analyze_request(self, request_text: str) -> AnalyzeResponse:
        """Validate and analyze a client project request."""
        return self.provider.analyze(request_text)
