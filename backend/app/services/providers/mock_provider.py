import asyncio
import random
import re
from collections.abc import AsyncIterator
from itertools import cycle

from .base import LLMProvider

CANNED_REPLIES = [
    "This is the FastAPI backend replying — no OpenAI or Gemini key is configured yet, so you're seeing a scripted response instead of a real one. Set LLM_PROVIDER in .env once you're ready to go live.",
    "The request made it from the browser, through your React app, over the network, and into this Python process — that round trip is the real thing now. Only the words themselves are canned.",
    "Once you add an API key, this exact function is where the real model's streamed tokens will come from. Nothing else in the app needs to change.",
    "Good — the composer, the stop button, and the conversation history are all talking to a live backend now. Swap the provider whenever you're ready.",
]


class MockProvider(LLMProvider):
    """Default provider. Streams a canned reply word-by-word with a
    slightly randomized cadence so it still feels like a real stream."""

    def __init__(self) -> None:
        self._replies = cycle(CANNED_REPLIES)

    async def stream_reply(self, messages: list[dict]) -> AsyncIterator[str]:
        reply = next(self._replies)
        words = reply.split(" ")

        await asyncio.sleep(0.5 + random.random() * 0.3)  # feels like "thinking"

        for i, word in enumerate(words):
            piece = word if i == 0 else " " + word
            yield piece
            pause = 0.13 if re.search(r"[.,]$", word) else 0.0
            await asyncio.sleep(0.04 + random.random() * 0.06 + pause)
