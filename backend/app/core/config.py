"""Configuration applicative."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Aero Electric Sim"
    app_version: str = "0.1.0"

    host: str = "127.0.0.1"
    port: int = 8000

    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    data_dir: Path = Path("data")
    sqlite_path: Path = Path("data/sim.sqlite3")

    sim_tick_hz: float = 10.0


settings = Settings()
settings.data_dir.mkdir(parents=True, exist_ok=True)
