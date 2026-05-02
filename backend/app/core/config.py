"""Configuration applicative."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Settings:
    app_name: str = "Aero Electric Sim"
    app_version: str = "0.1.0"

    host: str = field(default_factory=lambda: os.getenv("AERO_HOST", "127.0.0.1"))
    port: int = field(default_factory=lambda: int(os.getenv("AERO_PORT", "8000")))

    cors_origins: list[str] = field(default_factory=lambda: [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ])

    data_dir: Path = field(default_factory=lambda: Path(os.getenv("AERO_DATA_DIR", "data")))
    sqlite_path: Path = field(default_factory=lambda: Path(
        os.getenv("AERO_SQLITE_PATH", "data/sim.sqlite3")
    ))

    sim_tick_hz: float = 10.0


settings = Settings()
settings.data_dir.mkdir(parents=True, exist_ok=True)
