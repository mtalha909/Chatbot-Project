from fastapi import APIRouter, File, HTTPException, UploadFile

from ..services.transcription import get_transcriber

router = APIRouter()

MAX_AUDIO_BYTES = 15 * 1024 * 1024  # 15 MB — generous for a few minutes of speech


@router.post("/api/voice/transcribe")
async def transcribe_audio(audio: UploadFile = File(...)):
    """
    Accepts a recorded audio clip (whatever the browser's MediaRecorder
    produced — typically audio/webm) and returns its transcript as text.
    No auth required: this is a stateless utility, nothing is saved.
    """
    data = await audio.read()

    if not data:
        raise HTTPException(status_code=400, detail="Empty audio file")
    if len(data) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Audio file too large")

    transcriber = get_transcriber()
    try:
        text = await transcriber.transcribe(data, audio.content_type or "audio/webm")
    except Exception as exc:  # noqa: BLE001 - surface as a clean error to the client
        raise HTTPException(status_code=502, detail=f"Transcription failed: {exc}") from exc

    return {"text": text}
