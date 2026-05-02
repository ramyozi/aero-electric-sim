"""Persistance SQLite minimaliste pour les sessions exportées."""

from __future__ import annotations

import json
from datetime import datetime, timezone

import aiosqlite

from app.core.config import settings


CREATE_SQL = """
CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    profile_id TEXT NOT NULL,
    duration_s REAL NOT NULL,
    energy_consumed_kwh REAL NOT NULL,
    params_json TEXT NOT NULL,
    frames_json TEXT NOT NULL
);
"""


async def init_db() -> None:
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(settings.sqlite_path) as db:
        await db.execute(CREATE_SQL)
        await db.commit()


async def save_session(
    sid: str,
    profile_id: str,
    duration_s: float,
    energy_consumed_kwh: float,
    params: dict,
    frames: list[dict],
) -> None:
    async with aiosqlite.connect(settings.sqlite_path) as db:
        await db.execute(
            """
            INSERT OR REPLACE INTO sessions
            (id, created_at, profile_id, duration_s, energy_consumed_kwh,
             params_json, frames_json)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                sid,
                datetime.now(timezone.utc).isoformat(),
                profile_id,
                duration_s,
                energy_consumed_kwh,
                json.dumps(params, default=str),
                json.dumps(frames),
            ),
        )
        await db.commit()


async def list_saved_sessions() -> list[dict]:
    async with aiosqlite.connect(settings.sqlite_path) as db:
        cur = await db.execute(
            "SELECT id, created_at, profile_id, duration_s, energy_consumed_kwh "
            "FROM sessions ORDER BY created_at DESC"
        )
        rows = await cur.fetchall()
        return [
            {
                "id": r[0],
                "created_at": r[1],
                "profile_id": r[2],
                "duration_s": r[3],
                "energy_consumed_kwh": r[4],
            }
            for r in rows
        ]


async def load_session(sid: str) -> dict | None:
    async with aiosqlite.connect(settings.sqlite_path) as db:
        cur = await db.execute(
            "SELECT id, created_at, profile_id, duration_s, energy_consumed_kwh, "
            "params_json, frames_json FROM sessions WHERE id = ?",
            (sid,),
        )
        row = await cur.fetchone()
        if row is None:
            return None
        return {
            "id": row[0],
            "created_at": row[1],
            "profile_id": row[2],
            "duration_s": row[3],
            "energy_consumed_kwh": row[4],
            "params": json.loads(row[5]),
            "frames": json.loads(row[6]),
        }
