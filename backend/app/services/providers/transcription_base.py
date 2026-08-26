from abc import ABC, abstractmethod


class Transcriber(ABC):
    """Every speech-to-text provider implements this one method."""

    @abstractmethod
    async def transcribe(self, audio_bytes: bytes, mime_type: str) -> str:
        raise NotImplementedError
