from functools import lru_cache

from ..config import Settings, get_settings
from .providers.transcription_base import Transcriber


def _build_transcriber(settings: Settings) -> Transcriber:
    provider = settings.transcription_provider.lower()

    if provider == "gemini":
        from .providers.gemini_transcriber import GeminiTranscriber

        return GeminiTranscriber(api_key=settings.gemini_api_key, model=settings.gemini_model)

    if provider == "openai":
        from .providers.openai_transcriber import OpenAIWhisperTranscriber

        return OpenAIWhisperTranscriber(
            api_key=settings.openai_api_key, model=settings.openai_transcribe_model
        )

    raise ValueError(
        f"Unknown TRANSCRIPTION_PROVIDER '{settings.transcription_provider}'. Use 'gemini' or 'openai'."
    )


@lru_cache
def get_transcriber() -> Transcriber:
    return _build_transcriber(get_settings())
