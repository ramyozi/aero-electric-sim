# Simulateur de propulsion électrique pour avion léger

Prototype R&D simulant en temps réel le comportement d'une chaîne propulsive
électrique (batterie + moteur) pour un avion léger.

## Pile technique

- **Backend** : Python · FastAPI · NumPy · SciPy · WebSocket
- **Frontend** : React · TypeScript · Vite · Tailwind · Recharts
- **Données** : SQLite

## Aperçu rapide

```
aero-electric-sim/
├── backend/      # API + moteur de simulation
├── frontend/     # Dashboard temps réel
└── docs/         # Architecture & conception
```

## Démarrage

Voir [docs/LANCEMENT.md](docs/LANCEMENT.md).

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [API](docs/API.md)
- [Conception](docs/CONCEPTION.md)
