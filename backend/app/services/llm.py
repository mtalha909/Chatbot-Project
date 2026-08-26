from functools import lru_cache

from ..config import Settings, get_settings
from .providers.base import LLMProvider
from .providers.mock_provider import MockProvider


def _build_provider(settings: Settings) -> LLMProvider:
    provider = settings.llm_provider.lower()

    if provider == "mock":
        return MockProvider()

    if provider == "openai":
        from .providers.openai_provider import OpenAIProvider

        return OpenAIProvider(api_key=settings.openai_api_key, model=settings.openai_model)

    if provider == "gemini":
        from .providers.gemini_provider import GeminiProvider

        return GeminiProvider(api_key=settings.gemini_api_key, model=settings.gemini_model)

    raise ValueError(
        f"Unknown LLM_PROVIDER '{settings.llm_provider}'. Use 'mock', 'openai', or 'gemini'."
    )


@lru_cache
def get_llm_provider() -> LLMProvider:
    """Cached so the provider (and its API client) is built once, not per-request."""
    return _build_provider(get_settings())
