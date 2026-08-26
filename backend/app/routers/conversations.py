from fastapi import APIRouter, Depends, HTTPException

from ..auth import get_optional_claims
from ..db import get_db
from ..repositories.conversations import delete_conversation, list_conversations

router = APIRouter()


@router.get("/api/conversations")
async def get_conversations(claims: dict | None = Depends(get_optional_claims), db=Depends(get_db)):
    """Returns the signed-in user's saved conversations, most recent
    first. Guests (no valid token) get an empty list — the frontend
    falls back to its local demo conversations in that case."""
    if not claims:
        return []
    return await list_conversations(db, user_id=claims["sub"])


@router.delete("/api/conversations/{conversation_id}")
async def remove_conversation(
    conversation_id: str,
    claims: dict | None = Depends(get_optional_claims),
    db=Depends(get_db),
):
    if not claims:
        raise HTTPException(status_code=401, detail="Sign in required")
    deleted = await delete_conversation(db, user_id=claims["sub"], conversation_id=conversation_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"deleted": True}
