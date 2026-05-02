"""Endpoint WebSocket pour streaming temps réel des frames."""

from __future__ import annotations

import asyncio
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.models.schemas import TelemetryFrame
from app.services.session_manager import session_manager


router = APIRouter()


@router.websocket("/ws/sessions/{sid}")
async def websocket_session(ws: WebSocket, sid: str) -> None:
    await ws.accept()
    session = session_manager.get(sid)
    if session is None:
        await ws.send_json({"error": "session inconnue"})
        await ws.close()
        return

    queue: asyncio.Queue[TelemetryFrame] = asyncio.Queue(maxsize=200)

    async def listener(frame: TelemetryFrame) -> None:
        try:
            queue.put_nowait(frame)
        except asyncio.QueueFull:
            # Drop la frame la plus ancienne pour rester temps réel.
            try:
                queue.get_nowait()
            except Exception:
                pass
            await queue.put(frame)

    session.subscribe(listener)

    # Envoie l'historique récent au connect
    try:
        for f in session.frames[-50:]:
            await ws.send_text(f.model_dump_json())

        while True:
            frame = await queue.get()
            await ws.send_text(frame.model_dump_json())
    except WebSocketDisconnect:
        pass
    except Exception:
        try:
            await ws.close()
        except Exception:
            pass
    finally:
        session.unsubscribe(listener)
