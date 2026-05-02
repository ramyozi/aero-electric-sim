"""Gestion d'une session de simulation temps réel.

Une session encapsule :
- l'instance SimulationEngine,
- une boucle asynchrone qui pousse les frames aux abonnés,
- le statut (idle/running/paused/finished),
- les frames historisées en mémoire pour export.
"""

from __future__ import annotations

import asyncio
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Awaitable, Callable

from app.models.schemas import (
    SimulationParams,
    SimulationStatus,
    TelemetryFrame,
)
from app.simulation.engine import SimulationEngine


Listener = Callable[[TelemetryFrame], Awaitable[None]]


@dataclass
class Session:
    id: str
    params: SimulationParams
    created_at: datetime
    status: SimulationStatus = SimulationStatus.IDLE
    frames: list[TelemetryFrame] = field(default_factory=list)
    engine: SimulationEngine | None = None
    _task: asyncio.Task | None = None
    _listeners: list[Listener] = field(default_factory=list)
    _pause_event: asyncio.Event = field(default_factory=asyncio.Event)

    def __post_init__(self):
        self._pause_event.set()

    @property
    def duration_s(self) -> float:
        return self.frames[-1].t if self.frames else 0.0

    @property
    def energy_consumed_kwh(self) -> float:
        return self.frames[-1].energy_consumed_kwh if self.frames else 0.0

    def subscribe(self, listener: Listener) -> None:
        self._listeners.append(listener)

    def unsubscribe(self, listener: Listener) -> None:
        if listener in self._listeners:
            self._listeners.remove(listener)

    async def _broadcast(self, frame: TelemetryFrame) -> None:
        if not self._listeners:
            return
        await asyncio.gather(
            *(listener(frame) for listener in list(self._listeners)),
            return_exceptions=True,
        )


class SessionManager:
    """Gère plusieurs sessions concurrentes."""

    def __init__(self) -> None:
        self._sessions: dict[str, Session] = {}

    def create(self, params: SimulationParams) -> Session:
        sid = uuid.uuid4().hex[:12]
        session = Session(
            id=sid,
            params=params,
            created_at=datetime.now(timezone.utc),
        )
        session.engine = SimulationEngine(params)
        self._sessions[sid] = session
        return session

    def get(self, sid: str) -> Session | None:
        return self._sessions.get(sid)

    def list(self) -> list[Session]:
        return list(self._sessions.values())

    def remove(self, sid: str) -> None:
        s = self._sessions.pop(sid, None)
        if s and s._task and not s._task.done():
            s._task.cancel()

    async def start(self, sid: str) -> None:
        session = self._sessions.get(sid)
        if session is None or session.engine is None:
            return
        if session._task and not session._task.done():
            return
        session.status = SimulationStatus.RUNNING
        session._pause_event.set()
        session._task = asyncio.create_task(self._run_loop(session))

    async def pause(self, sid: str) -> None:
        s = self._sessions.get(sid)
        if s and s.status == SimulationStatus.RUNNING:
            s.status = SimulationStatus.PAUSED
            s._pause_event.clear()

    async def resume(self, sid: str) -> None:
        s = self._sessions.get(sid)
        if s and s.status == SimulationStatus.PAUSED:
            s.status = SimulationStatus.RUNNING
            s._pause_event.set()

    async def stop(self, sid: str) -> None:
        s = self._sessions.get(sid)
        if not s:
            return
        s.status = SimulationStatus.FINISHED
        s._pause_event.set()
        if s._task and not s._task.done():
            s._task.cancel()
            try:
                await s._task
            except (asyncio.CancelledError, Exception):
                pass

    async def reset(self, sid: str) -> None:
        s = self._sessions.get(sid)
        if not s:
            return
        await self.stop(sid)
        s.frames.clear()
        if s.engine:
            s.engine.reset()
        s.status = SimulationStatus.IDLE

    async def _run_loop(self, session: Session) -> None:
        engine = session.engine
        if engine is None:
            return
        tick_hz = max(session.params.tick_hz, 0.1)
        period = 1.0 / tick_hz
        dt_sim = period  # 1s simu pour 1s wall-clock
        try:
            while True:
                await session._pause_event.wait()
                if session.status == SimulationStatus.FINISHED:
                    break
                if engine._t >= engine.duration_s or engine.battery.state.soc <= 0.0:
                    session.status = SimulationStatus.FINISHED
                    break
                start = time.perf_counter()
                frame = engine.step(dt_sim)
                session.frames.append(frame)
                await session._broadcast(frame)
                # Cadence "wall-clock"
                elapsed = time.perf_counter() - start
                await asyncio.sleep(max(0.0, period - elapsed))
        except asyncio.CancelledError:
            pass
        except Exception:
            session.status = SimulationStatus.ERROR
            raise


session_manager = SessionManager()
