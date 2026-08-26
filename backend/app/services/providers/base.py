from abc import ABC, abstractmethod
from collections.abc import AsyncIterator


class LLMProvider(ABC):
    """
    Every provider (mock, OpenAI, Gemini, ...) implements this one method.
    The router and the frontend don't know or care which provider is
    behind it — that's the point of the abstraction.
    """

    @abstractmethod
    async def stream_reply(self, messages: list[dict]) -> AsyncIterator[str]:
        """
        messages: full conversation history, oldest first, as
                  [{"role": "user" | "assistant", "content": "..."}]
        yields:   response text in small pieces, as they become available
        """
        raise NotImplementedError
        yield  # pragma: no cover - makes this an async generator for type checkers
