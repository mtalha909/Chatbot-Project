from collections.abc import AsyncIterator

from .base import LLMProvider


class OpenAIProvider(LLMProvider):
    """
    Requires: pip install openai
    Env vars: OPENAI_API_KEY, OPENAI_MODEL
    """

    def __init__(self, api_key: str, model: str) -> None:
        if not api_key:
            raise ValueError("OPENAI_API_KEY is not set")
        try:
            from openai import AsyncOpenAI
        except ImportError as exc:
            raise ImportError(
                "The 'openai' package isn't installed. Run: pip install openai"
            ) from exc

        self._client = AsyncOpenAI(api_key=api_key)
        self._model = model

    async def stream_reply(self, messages: list[dict]) -> AsyncIterator[str]:
        stream = await self._client.chat.completions.create(
            model=self._model,
            messages=messages,  # already in OpenAI's {role, content} shape
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
