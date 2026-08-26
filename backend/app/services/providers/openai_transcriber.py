import io

from .transcription_base import Transcriber

_EXT_BY_MIME = {
    "webm": "webm",
    "wav": "wav",
    "mpeg": "mp3",
    "mp3": "mp3",
    "mp4": "mp4",
    "m4a": "m4a",
    "ogg": "ogg",
}


def _guess_extension(mime_type: str) -> str:
    for key, ext in _EXT_BY_MIME.items():
        if key in mime_type:
            return ext
    return "webm"


class OpenAIWhisperTranscriber(Transcriber):
    """
    Requires: pip install openai
    Env vars: OPENAI_API_KEY, OPENAI_TRANSCRIBE_MODEL

    Defaults to "gpt-transcribe" — OpenAI's current recommended
    transcription model as of mid-2026, which replaced whisper-1 as
    the default for new integrations (cheaper and more accurate).
    Set OPENAI_TRANSCRIBE_MODEL=whisper-1 instead if you specifically
    need word-level timestamps or the translate-to-English behavior,
    which the newer model doesn't provide.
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

    async def transcribe(self, audio_bytes: bytes, mime_type: str) -> str:
        file_obj = io.BytesIO(audio_bytes)
        file_obj.name = f"audio.{_guess_extension(mime_type)}"

        result = await self._client.audio.transcriptions.create(
            model=self._model,
            file=file_obj,
        )
        return (result.text or "").strip()
