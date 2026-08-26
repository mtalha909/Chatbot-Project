from .transcription_base import Transcriber


class GeminiTranscriber(Transcriber):
    """
    Requires: pip install google-genai (already installed for chat)
    Env vars: GEMINI_API_KEY (reused from chat), GEMINI_MODEL

    Gemini handles audio natively as part of generate_content — no
    separate transcription endpoint or model needed, unlike OpenAI
    (which has a dedicated audio.transcriptions API). This just asks
    the same chat model to transcribe instead of converse.
    """

    def __init__(self, api_key: str, model: str) -> None:
        if not api_key:
            raise ValueError("GEMINI_API_KEY is not set")
        try:
            from google import genai
        except ImportError as exc:
            raise ImportError(
                "The 'google-genai' package isn't installed. Run: pip install google-genai"
            ) from exc

        self._client = genai.Client(api_key=api_key)
        self._model = model

    async def transcribe(self, audio_bytes: bytes, mime_type: str) -> str:
        from google.genai import types

        response = await self._client.aio.models.generate_content(
            model=self._model,
            contents=[
                "Transcribe this audio exactly as spoken, word for word. "
                "Reply with only the transcript text and nothing else — "
                "no preamble, no quotation marks, no commentary.",
                types.Part.from_bytes(data=audio_bytes, mime_type=mime_type),
            ],
        )
        return (response.text or "").strip()
