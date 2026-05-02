"""Endpoints REST."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    SessionInfo,
    SimulationParams,
    SimulationStatus,
    TelemetryFrame,
)
from app.services.session_manager import session_manager
from app.simulation.flight_profile import list_profiles


router = APIRouter()


@router.get("/profiles", tags=["profiles"])
def get_profiles():
    return list_profiles()


@router.get("/sessions", response_model=list[SessionInfo], tags=["sessions"])
def get_sessions() -> list[SessionInfo]:
    return [
        SessionInfo(
            id=s.id,
            created_at=s.created_at,
            profile_id=s.params.profile_id,
            status=s.status,
            duration_s=s.duration_s,
            energy_consumed_kwh=s.energy_consumed_kwh,
        )
        for s in session_manager.list()
    ]


@router.post("/sessions", response_model=SessionInfo, tags=["sessions"])
def create_session(params: SimulationParams) -> SessionInfo:
    s = session_manager.create(params)
    return SessionInfo(
        id=s.id,
        created_at=s.created_at,
        profile_id=s.params.profile_id,
        status=s.status,
        duration_s=0.0,
        energy_consumed_kwh=0.0,
    )


@router.get("/sessions/{sid}", tags=["sessions"])
def get_session(sid: str) -> dict:
    s = session_manager.get(sid)
    if s is None:
        raise HTTPException(404, "Session inconnue")
    return {
        "id": s.id,
        "created_at": s.created_at,
        "profile_id": s.params.profile_id,
        "status": s.status,
        "duration_s": s.duration_s,
        "energy_consumed_kwh": s.energy_consumed_kwh,
        "params": s.params,
    }


@router.get(
    "/sessions/{sid}/frames",
    response_model=list[TelemetryFrame],
    tags=["sessions"],
)
def get_session_frames(sid: str, limit: int | None = None) -> list[TelemetryFrame]:
    s = session_manager.get(sid)
    if s is None:
        raise HTTPException(404, "Session inconnue")
    frames = s.frames
    if limit:
        frames = frames[-limit:]
    return frames


@router.post("/sessions/{sid}/start", tags=["sessions"])
async def start(sid: str):
    if session_manager.get(sid) is None:
        raise HTTPException(404, "Session inconnue")
    await session_manager.start(sid)
    return {"status": SimulationStatus.RUNNING}


@router.post("/sessions/{sid}/pause", tags=["sessions"])
async def pause(sid: str):
    await session_manager.pause(sid)
    return {"status": SimulationStatus.PAUSED}


@router.post("/sessions/{sid}/resume", tags=["sessions"])
async def resume(sid: str):
    await session_manager.resume(sid)
    return {"status": SimulationStatus.RUNNING}


@router.post("/sessions/{sid}/stop", tags=["sessions"])
async def stop(sid: str):
    await session_manager.stop(sid)
    return {"status": SimulationStatus.FINISHED}


@router.post("/sessions/{sid}/reset", tags=["sessions"])
async def reset(sid: str):
    await session_manager.reset(sid)
    return {"status": SimulationStatus.IDLE}


@router.delete("/sessions/{sid}", tags=["sessions"])
async def delete_session(sid: str):
    await session_manager.stop(sid)
    session_manager.remove(sid)
    return {"status": "deleted"}
