"""Application settings, loaded from environment variables (12-factor).

Every provider choice (STT, LLM, storage) is a setting, so the same image runs locally
with faster-whisper + MinIO and in production with a hosted STT API + Cloudflare R2.
"""

from enum import StrEnum
from functools import lru_cache

from pydantic import Field, PostgresDsn, RedisDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    LOCAL = "local"
    TEST = "test"
    PRODUCTION = "production"


class STTBackend(StrEnum):
    FASTER_WHISPER = "faster_whisper"
    OPENAI = "openai"
    FAKE = "fake"


class LLMBackend(StrEnum):
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    FAKE = "fake"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- app ---
    environment: Environment = Environment.LOCAL
    app_name: str = "InterviewCoach API"
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    # --- infra ---
    database_url: PostgresDsn = PostgresDsn(
        "postgresql+asyncpg://interviewcoach:interviewcoach@localhost:5432/interviewcoach"
    )
    redis_url: RedisDsn = RedisDsn("redis://localhost:6379/0")

    # --- object storage (MinIO locally, R2 in production) ---
    s3_endpoint_url: str = "http://localhost:9000"
    s3_public_endpoint_url: str | None = None
    s3_bucket: str = "interviewcoach-audio"
    s3_access_key: str = "minioadmin"
    s3_secret_key: str = "minioadmin"  # noqa: S105 - local default only
    s3_region: str = "auto"

    # --- auth ---
    jwt_secret: str = "change-me-in-production"  # noqa: S105 - overridden via env
    access_token_ttl_minutes: int = 15
    refresh_token_ttl_days: int = 14
    github_client_id: str | None = None
    github_client_secret: str | None = None

    # --- AI providers ---
    stt_backend: STTBackend = STTBackend.FASTER_WHISPER
    whisper_model_size: str = "small"
    whisper_compute_type: str = "int8"
    llm_backend: LLMBackend = LLMBackend.ANTHROPIC
    llm_model: str = "claude-haiku-5-5"
    anthropic_api_key: str | None = None
    openai_api_key: str | None = None

    # --- limits / cost protection / privacy ---
    max_audio_bytes: int = 8 * 1024 * 1024
    max_audio_seconds: int = 180
    daily_eval_quota: int = 20
    guest_daily_eval_quota: int = 3
    audio_retention_days: int = 30

    @property
    def is_production(self) -> bool:
        return self.environment is Environment.PRODUCTION


@lru_cache
def get_settings() -> Settings:
    return Settings()
