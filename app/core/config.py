from functools import lru_cache

from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Konfiguracja aplikacji pobierana z zmiennych środowiskowych."""

    app_name: str = "ParaWeather"
    weather_api_url: AnyHttpUrl = Field(
        default_factory=lambda: AnyHttpUrl("https://api.open-meteo.com/v1/forecast"),
        alias="WEATHER_API_URL",
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


@lru_cache
def get_settings() -> Settings:
    """Zwraca zapisane w pamięci ustawienia aplikacji."""
    return Settings()
