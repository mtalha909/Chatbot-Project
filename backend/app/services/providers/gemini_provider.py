from collections.abc import AsyncIterator

from .base import LLMProvider


class GeminiProvider(LLMProvider):
    """
    Requires: pip install google-genai
    Env vars: GEMINI_API_KEY, GEMINI_MODEL

    Uses Google's current unified SDK (google-genai). The older
    google-generativeai package is deprecated — don't use it here.
    """

    def __init__(self, api_key: str, model: str) -> None:
        if not api_key:
            raise ValueError("GEMINI_API_KEY is not set")
        try:
            from google import genai
        except ImportError as exc:
            raise ImportError(
                "The 'google-genai' package isn't installed. Run: pip install google-genai"
            ) from exc

        self._client = genai.Client(api_key=api_key)
        self._model = model

    async def stream_reply(self, messages: list[dict]) -> AsyncIterator[str]:
        # Gemini's roles are "user" / "model" (not "assistant"), and each
        # message is {"role": ..., "parts": [{"text": ...}]}.
        contents = [
            {
                "role": "model" if m["role"] == "assistant" else "user",
                "parts": [{"text": m["content"]}],
            }
            for m in messages
        ]

        stream = await self._client.aio.models.generate_content_stream(
            model=self._model,
            contents=contents,
        )
        async for chunk in stream:
            if chunk.text:
                yield chunk.text
