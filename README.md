# Simulateur de propulsion électrique pour avion léger

Prototype R&D simulant en temps réel le comportement d'une chaîne propulsive
électrique (batterie + moteur + hélice) sur un avion léger, avec un
dashboard web pour visualiser la télémétrie.

## Pile technique

- **Backend** : Python · FastAPI · NumPy · SciPy · WebSocket · aiosqlite
- **Frontend** : React · TypeScript · Vite · Tailwind · Recharts
- **Données** : SQLite

## Fonctionnalités

- Boucle de simulation temps réel (cadence configurable)
- Modèles physiques : aérodynamique, moteur BLDC, batterie Li-Ion, thermique
- Profils de mission prédéfinis (croisière, formation, endurance, démo)
- Paramètres modifiables (avion, batterie, moteur, conditions ambiantes)
- Dashboard cockpit-style : KPI, graphiques temps réel, journal d'événements
- Export JSON et historique local SQLite
- Tests backend (24 tests)

## Structure

```
aero-electric-sim/
├── backend/      # API FastAPI + moteur de simulation
│   ├── app/
│   │   ├── api/           # REST + WebSocket
│   │   ├── core/          # Config + DB
│   │   ├── models/        # Schémas Pydantic
│   │   ├── services/      # SessionManager, exporter
│   │   └── simulation/    # Aero, batterie, moteur, engine
│   └── tests/             # pytest
├── frontend/     # Dashboard React
│   └── src/
│       ├── components/
│       ├── hooks/
│       └── services/
├── docs/         # Architecture & conception
└── scripts/      # Lancement local
```

## Démarrage

Voir [docs/LANCEMENT.md](docs/LANCEMENT.md) pour le détail.

```bash
# Terminal 1
cd backend && pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000

# Terminal 2
cd frontend && npm install && npm run dev
```

UI sur <http://127.0.0.1:5173>.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [API](docs/API.md)
- [Conception](docs/CONCEPTION.md)
- [Lancement local](docs/LANCEMENT.md)
- Diagrammes Mermaid : [`docs/diagrams/`](docs/diagrams/)

## Tests

```bash
cd backend && python -m pytest -q
```

## Licence

Projet de prototype / portfolio. Pas de licence redistributive.
