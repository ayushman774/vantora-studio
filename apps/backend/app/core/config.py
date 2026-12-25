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

    director_provider: Literal["deterministic", "chat-completions"] = "deterministic"
    director_provider_url: str | None = None
    director_provider_model: str | None = None
    director_provider_api_key: SecretStr | None = None
    director_provider_timeout: float = Field(default=15, gt=0, le=60)
    director_provider_fallback: bool = False

    @model_validator(mode="after")
    def validate_providers(self) -> Self:
        if self.animation_provider == "chat-completions":
            validate_endpoint("animation", self.animation_provider_url, self.animation_provider_model)
        if self.director_provider == "chat-completions":
            validate_endpoint("director", self.director_provider_url, self.director_provider_model)
        return self


def validate_endpoint(feature: str, endpoint: str | None, model: str | None) -> None:
    if not endpoint or not model or not model.strip():
        raise ValueError(f"Configure an {feature} provider URL and model")
    url = urlsplit(endpoint)
    loopback = url.hostname in {"localhost", "127.0.0.1", "::1"}
    if (
        not url.hostname or not url.path or url.username or url.password or url.query or url.fragment
        or not (url.scheme == "https" or (url.scheme == "http" and loopback))
    ):
        raise ValueError(f"Use an HTTPS {feature} provider endpoint or a loopback HTTP endpoint")


settings = Settings()
