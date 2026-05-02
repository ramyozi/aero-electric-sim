"""Export JSON d'une session de simulation."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.services.session_manager import Session


def session_to_export(session: Session) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "id": session.id,
        "created_at": session.created_at.isoformat(),
        "status": session.status.value,
        "profile_id": session.params.profile_id,
        "params": session.params.model_dump(mode="json"),
        "summary": {
            "duration_s": session.duration_s,
            "energy_consumed_kwh": session.energy_consumed_kwh,
            "n_frames": len(session.frames),
            "final_soc": session.frames[-1].battery_soc if session.frames else None,
            "min_voltage_v": (
                min(f.battery_voltage_v for f in session.frames)
                if session.frames else None
            ),
            "peak_motor_temp_c": (
                max(f.motor_temp_c for f in session.frames)
                if session.frames else None
            ),
            "peak_battery_temp_c": (
                max(f.battery_temp_c for f in session.frames)
                if session.frames else None
            ),
        },
        "frames": [f.model_dump(mode="json") for f in session.frames],
    }
