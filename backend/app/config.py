from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # General
    cors_origins: str = "http://localhost:5173"

    # LLM provider selection
    llm_provider: str = "mock"  # mock | openai | gemini

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    # Voice input (speech-to-text). Defaults to Gemini since that's
    # already configured for chat above — no second key needed.
    transcription_provider: str = "gemini"  # gemini | openai
    openai_transcribe_model: str = "gpt-transcribe"

    # Auth
    require_auth: bool = False
    clerk_jwks_url: str = ""
    clerk_issuer: str = ""

    # MongoDB (used for persisting conversations)
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "inkling"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
