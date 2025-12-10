from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    github_token: str = ""
    anthropic_api_key: str = ""
    database_url: str = "sqlite+aiosqlite:///./codesentinel.db"
    debug: bool = False

    # API Settings
    api_v1_prefix: str = "/api/v1"
    project_name: str = "CodeSentinel AI"

    # Claude Settings
    claude_model: str = "claude-sonnet-4-20250514"
    max_diff_tokens: int = 100000

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
