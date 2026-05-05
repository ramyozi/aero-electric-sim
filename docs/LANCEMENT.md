# Lancement local

## Prérequis

- Python ≥ 3.11
- Node.js ≥ 20

## Backend

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate   # ou .venv/bin/activate sous Linux/macOS
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

API disponible sur <http://127.0.0.1:8000>.
Documentation OpenAPI auto-générée sur <http://127.0.0.1:8000/docs>.

## Frontend

```bash
cd frontend
npm install
npm run dev
```

UI disponible sur <http://127.0.0.1:5173>.
Vite proxifie automatiquement `/api` et `/ws` vers le backend.

## Tests backend

```bash
cd backend
python -m pytest -q
```

## Build frontend (production)

```bash
cd frontend
npm run build
```

Le build statique se trouve dans `frontend/dist/`.

## Scripts utilitaires

- `scripts/start.bat` — lance backend + frontend en deux fenêtres (Windows)
- `scripts/start.sh` — équivalent shell (Linux/macOS, WSL, Git Bash)
