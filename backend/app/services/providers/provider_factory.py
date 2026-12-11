"""Provider factory for per-request selection of Mock or Gemini providers."""

from app.core.config import DEFAULT_PROVIDER, SUPPORTED_PROVIDERS, Settings
from app.services.providers.base import (
    BaseAnalysisProvider,
    ProviderConfigurationError,
)
from app.services.providers.gemini_provider import GeminiAnalysisProvider
from app.services.providers.mock_provider import MockAnalysisProvider


def create_analysis_provider(
    provider_name: str | None,
    settings: Settings,
) -> BaseAnalysisProvider:
    """Instantiate the explicitly requested provider without falling back to mock."""
    selected = (provider_name or DEFAULT_PROVIDER).strip().lower()

    if selected == "mock":
        return MockAnalysisProvider()
    if selected == "gemini":
        return GeminiAnalysisProvider(settings=settings)

    raise ProviderConfigurationError(
        f"Unsupported provider '{provider_name}'. "
        f"Supported providers: {', '.join(SUPPORTED_PROVIDERS)}."
    )
