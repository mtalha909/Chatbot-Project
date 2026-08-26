from fastapi import APIRouter, Depends

from ..config import get_settings
from ..db import get_db

router = APIRouter()


@router.get("/api/health")
async def health(db=Depends(get_db)):
    settings = get_settings()

    mongo_ok = True
    mongo_error = None
    try:
        await db.command("ping")
    except Exception as exc:  # noqa: BLE001 - report, don't crash the health check
        mongo_ok = False
        mongo_error = str(exc)

    return {
        "status": "ok",
        "llm_provider": settings.llm_provider,
        "auth_required": settings.require_auth,
        "mongodb_connected": mongo_ok,
        "mongodb_error": mongo_error,
    }
