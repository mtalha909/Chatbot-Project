"""
All MongoDB reads/writes for conversations live here — routers call
these functions rather than touching `db.conversations` directly, so
the query shape only has to be figured out in one place.

Document shape, in the `conversations` collection:
{
  "_id": "c-1737500000000",     # client-generated string id (matches
                                  # the id the frontend already creates
                                  # locally when you click "New chat")
  "user_id": "user_2abc...",     # Clerk's `sub` claim
  "title": "Debugging CORS on /api/chat",
  "messages": [
    {"id": "u-...", "role": "user", "content": "...", "time": "9:41 AM"},
    {"id": "a-...", "role": "assistant", "content": "...", "time": "9:41 AM"}
  ],
  "created_at": <UTC datetime>,
  "updated_at": <UTC datetime>
}
"""

from datetime import datetime, timezone


def _title_from_text(text: str, limit: int = 48) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit].rstrip() + "…"


def _time_label(dt: datetime) -> str:
    return dt.strftime("%I:%M %p").lstrip("0")


def _group_for(dt: datetime) -> str:
    today = datetime.now(timezone.utc).date()
    return "Today" if dt.date() == today else "Earlier"


async def list_conversations(db, user_id: str) -> list[dict]:
    cursor = db.conversations.find({"user_id": user_id}).sort("updated_at", -1)
    docs = await cursor.to_list(length=200)
    return [
        {
            "id": d["_id"],
            "title": d.get("title", "New conversation"),
            "group": _group_for(d.get("updated_at", datetime.now(timezone.utc))),
            "messages": d.get("messages", []),
        }
        for d in docs
    ]


async def save_exchange(
    db,
    *,
    user_id: str,
    conversation_id: str,
    user_text: str,
    assistant_text: str,
) -> None:
    """Appends one user message + one assistant reply to a conversation,
    creating the conversation document on first use (upsert)."""
    now = datetime.now(timezone.utc)
    stamp = _time_label(now)
    base_ms = int(now.timestamp() * 1000)

    new_messages = [
        {"id": f"u-{base_ms}", "role": "user", "content": user_text, "time": stamp},
        {"id": f"a-{base_ms + 1}", "role": "assistant", "content": assistant_text, "time": stamp},
    ]

    existing = await db.conversations.find_one({"_id": conversation_id}, {"_id": 1})

    set_fields = {"updated_at": now, "user_id": user_id}
    if not existing:
        set_fields["title"] = _title_from_text(user_text)

    await db.conversations.update_one(
        {"_id": conversation_id},
        {
            "$push": {"messages": {"$each": new_messages}},
            "$set": set_fields,
            "$setOnInsert": {"created_at": now},
        },
        upsert=True,
    )


async def delete_conversation(db, user_id: str, conversation_id: str) -> bool:
    result = await db.conversations.delete_one({"_id": conversation_id, "user_id": user_id})
    return result.deleted_count > 0
