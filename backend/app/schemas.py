from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    conversation_id: str | None = None
    # Full message history for this conversation, oldest first.
    # Sending the whole thread (not just the latest message) is what
    # gives the model multi-turn memory — see services/llm.py.
    messages: list[ChatMessage] = Field(default_factory=list)
