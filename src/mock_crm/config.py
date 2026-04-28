from functools import lru_cache
from typing import Annotated

from pydantic import BeforeValidator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


def _split_paths(v: object) -> object:
    if isinstance(v, str):
        return [p.strip() for p in v.split(",") if p.strip()]
    return v


ExemptPaths = Annotated[list[str], NoDecode, BeforeValidator(_split_paths)]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    mock_api_key: str
    admin_token: str
    database_url: str = "sqlite:////data/mock.db"
    rate_limit_probability: float = 0.05
    error_5xx_probability: float = 0.02
    random_seed: int = 42
    chaos_exempt_paths: ExemptPaths = ["/admin", "/docs", "/openapi.json"]
    log_level: str = "INFO"
    port: int = 8000


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
