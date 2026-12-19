from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """App settings. Override with environment variables prefixed IOT_ or in .env."""

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_prefix="IOT_",
        extra="ignore",
    )

    # If set, every request must send header X-API-Key with this value.
    api_key: str | None = None

    # The Assistant SDK does not support "th-TH", so commands are sent in English.
    language: str = "en-US"

    client_secret_file: Path = BASE_DIR / "credentials" / "client_secret.json"
    token_file: Path = BASE_DIR / "credentials" / "token.json"
    reply_audio_file: Path = BASE_DIR / "data" / "last_reply.mp3"


settings = Settings()
