from pathlib import Path
from typing import Literal, Self
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="STUDIO_", env_file=".env", extra="ignore", hide_input_in_errors=True,
    )
    env: str = "development"
    data_root: Path = Path.home() / ".vantora-studio"
    log_level: str = "INFO"
    animation_provider: Literal["deterministic", "chat-completions"] = "deterministic"
    animation_provider_url: str | None = None
    animation_provider_model: str | None = None
    animation_provider_api_key: SecretStr | None = None
    animation_provider_timeout: float = Field(default=15, gt=0, le=60)
    animation_provider_fallback: bool = False

    @model_validator(mode="after")
    def validate_animation_provider(self) -> Self:
        if self.animation_provider == "deterministic":
            return self
        if not self.animation_provider_url or not self.animation_provider_model or not self.animation_provider_model.strip():
            raise ValueError("Configure an animation provider URL and model")
        url = urlsplit(self.animation_provider_url)
        loopback = url.hostname in {"localhost", "127.0.0.1", "::1"}
        if (
            not url.hostname or not url.path or url.username or url.password or url.query or url.fragment
            or not (url.scheme == "https" or (url.scheme == "http" and loopback))
        ):
            raise ValueError("Use an HTTPS animation provider endpoint or a loopback HTTP endpoint")
        return self

settings = Settings()
