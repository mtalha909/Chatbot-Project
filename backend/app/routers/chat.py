import logging

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from starlette.background import BackgroundTask

from ..auth import get_optional_claims
from ..db import get_db
from ..repositories.conversations import save_exchange
from ..schemas import ChatRequest
from ..services.llm import get_llm_provider

router = APIRouter()
logger = logging.getLogger(__name__)


def _friendly_error_message(exc: Exception) -> str:
    """
    Provider SDKs (OpenAI, Gemini) each raise their own exception types
    with their own message formats, so this looks for patterns in the
    text rather than importing every provider's specific error classes.
    Good enough to tell you *what kind* of problem it is at a glance.
    """
    text = str(exc)
    lowered = text.lower()

    if "503" in text or "unavailable" in lowered or "overloaded" in lowered:
        return "The AI provider is temporarily overloaded (503). This is on their end — try again in a moment."
    if "429" in text or "rate limit" in lowered or "quota" in lowered:
        return "Rate limit or quota reached for the AI provider. Wait a bit before trying again."
    if "401" in text or "403" in text or "unauthorized" in lowered or "api key" in lowered:
        return "The AI provider rejected the request — double-check the API key in backend/.env."
    if "404" in text or "not found" in lowered:
        return "The configured model name wasn't found — check OPENAI_MODEL / GEMINI_MODEL in backend/.env."
    return "Something went wrong generating a reply. Check the uvicorn terminal for the full error."


@router.post("/api/chat/stream")
async def chat_stream(
    payload: ChatRequest,
    claims: dict | None = Depends(get_optional_claims),
    db=Depends(get_db),
):
    """
    Streams the assistant's reply back as plain text chunks. If the
    request came from a signed-in user, the exchange is saved to
    MongoDB in the background once the stream finishes — after the
    response has already been sent, so it doesn't add latency.

    If the provider (OpenAI/Gemini) fails partway through — rate
    limits, an outage, a bad key — that failure is caught here and
    turned into a short, readable message sent back as the reply
    itself, instead of crashing the request. The full technical error
    is still logged to the terminal for debugging. Failed exchanges
    aren't persisted, so a temporary outage doesn't pollute saved
    conversation history (or get replayed back to the model as fake
    context on the next message).
    """
    provider = get_llm_provider()
    messages = [m.model_dump() for m in payload.messages]
    user_id = claims.get("sub") if claims else None
    user_text = messages[-1]["content"] if messages else ""

    collected: list[str] = []
    had_error = False

    async def token_stream():
        nonlocal had_error
        try:
            async for chunk in provider.stream_reply(messages):
                collected.append(chunk)
                yield chunk
        except Exception as exc:  # noqa: BLE001 - any provider failure lands here
            logger.exception("LLM provider failed mid-stream")
            had_error = True
            message = _friendly_error_message(exc)
            collected.clear()
            collected.append(message)
            yield message

    async def persist():
        if had_error or not user_id or not payload.conversation_id:
            return
        await save_exchange(
            db,
            user_id=user_id,
            conversation_id=payload.conversation_id,
            user_text=user_text,
            assistant_text="".join(collected),
        )

    return StreamingResponse(
        token_stream(),
        media_type="text/plain; charset=utf-8",
        background=BackgroundTask(persist),
    )