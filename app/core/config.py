from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_ENV_PATH = _PROJECT_ROOT / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(_ENV_PATH), env_file_encoding="utf-8", extra="ignore")

    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.5-flash"
    gemini_timeout_seconds: int = 120
    gemini_max_retries: int = 3
    gemini_retry_backoff_seconds: float = 1.25
    gemini_max_parallel_requests: int = 3
    log_level: str = "INFO"
    max_conflict_pairs: int = 120
    rate_limit_per_minute: int = 40
    api_key: str | None = None


settings = Settings()
