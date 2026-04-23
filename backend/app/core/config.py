from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

load_dotenv()  # ensures env is loaded


class Settings(BaseSettings):
    app_name: str = "Healthcare HCP Interaction Logger"
    debug: bool = True

    # 🔴 make it required (fail-fast)
    groq_api_key: str
    groq_model: str = "llama-3.3-70b-versatile"  # gemma2-9b-it deprecated
    database_url: str = "sqlite:///./hcp_crm.db"

    allowed_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"]
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()