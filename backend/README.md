# Backend

API FastAPI + moteur de simulation.

## Lancement

```bash
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

- API : <http://127.0.0.1:8000>
- OpenAPI : <http://127.0.0.1:8000/docs>

## Tests

```bash
python -m pytest -q
```

## Variables d'environnement

| Variable | Défaut | Description |
|---|---|---|
| `AERO_HOST` | `127.0.0.1` | Adresse d'écoute |
| `AERO_PORT` | `8000` | Port HTTP |
| `AERO_DATA_DIR` | `data` | Dossier persistance |
| `AERO_SQLITE_PATH` | `data/sim.sqlite3` | Chemin base SQLite |

## Modules

Voir [`docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md).
