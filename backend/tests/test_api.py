"""Tests d'intégration de l'API."""

import asyncio

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.schemas import SimulationParams
from app.services.session_manager import session_manager


@pytest.fixture(autouse=True)
def _clear_sessions():
    for s in list(session_manager.list()):
        session_manager.remove(s.id)
    yield


def test_health():
    with TestClient(app) as client:
        r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_profiles():
    with TestClient(app) as client:
        r = client.get("/api/profiles")
    assert r.status_code == 200
    data = r.json()
    ids = {p["id"] for p in data}
    assert {"cruise_short", "training", "demo"}.issubset(ids)


def test_creation_session_et_export_vide():
    with TestClient(app) as client:
        r = client.post(
            "/api/sessions",
            json=SimulationParams(profile_id="demo").model_dump(mode="json"),
        )
        assert r.status_code == 200
        sid = r.json()["id"]

        r2 = client.get(f"/api/sessions/{sid}/export")
        assert r2.status_code == 200
        payload = r2.json()
        assert payload["id"] == sid
        assert payload["frames"] == []


def test_session_inconnue_404():
    with TestClient(app) as client:
        r = client.get("/api/sessions/inconnue")
    assert r.status_code == 404
