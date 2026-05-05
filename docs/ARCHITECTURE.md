# Architecture

## Vue d'ensemble

```
┌──────────────────┐    HTTP /api    ┌────────────────────────────┐
│                  │◀──────────────▶│                            │
│   Frontend       │                 │   Backend FastAPI          │
│   React + Vite   │   WS /ws/...    │   ├ API REST              │
│                  │◀──────────────▶│   ├ WebSocket stream      │
│                  │                 │   ├ Session manager       │
└──────────────────┘                 │   └ Moteur de simulation  │
                                     │       ├ Aéro              │
                                     │       ├ Batterie          │
                                     │       ├ Moteur électrique │
                                     │       └ Profils de vol    │
                                     └────────────┬───────────────┘
                                                  │
                                                  ▼
                                            SQLite (historique)
```

## Backend (`backend/app/`)

| Module | Rôle |
|---|---|
| `main.py` | Création de l'application FastAPI, montage des routeurs |
| `core/config.py` | Configuration (env vars) |
| `core/database.py` | Persistance SQLite (sessions sauvegardées) |
| `models/schemas.py` | Schémas Pydantic partagés (params, télémétrie) |
| `simulation/aero.py` | Aérodynamique (polaire parabolique, ISA simplifiée) |
| `simulation/battery.py` | Modèle batterie Li-Ion (OCV, R interne, thermique) |
| `simulation/motor.py` | Moteur BLDC + cartographie rendement |
| `simulation/flight_profile.py` | Profils de mission prédéfinis |
| `simulation/engine.py` | Boucle de simulation assemblant les composants |
| `services/session_manager.py` | Gestion des sessions et boucle async |
| `services/exporter.py` | Export JSON normalisé |
| `api/rest.py` | Endpoints REST |
| `api/websocket.py` | Streaming temps réel des frames |

## Frontend (`frontend/src/`)

| Module | Rôle |
|---|---|
| `main.tsx` / `App.tsx` | Entrée + composition de la page |
| `services/api.ts` | Client REST + paramètres par défaut |
| `hooks/useWebSocket.ts` | Souscription WebSocket et bufferisation des frames |
| `components/Header.tsx` | Barre supérieure (statut, WS, session) |
| `components/KPIBar.tsx` | Indicateurs principaux |
| `components/BatteryPanel.tsx` | État batterie (SoC, U/I, T°) |
| `components/MotorPanel.tsx` | État moteur (P, η, RPM, T°) |
| `components/Charts.tsx` | Graphiques temps réel Recharts |
| `components/MissionPanel.tsx` | Sélection profil et conditions ambiantes |
| `components/ParametersPanel.tsx` | Édition des paramètres avion/batterie/moteur |
| `components/Controls.tsx` | Boutons start/pause/stop/reset/export |
| `components/Logs.tsx` | Journal d'événements |
| `components/HistoryPanel.tsx` | Historique des sessions sauvegardées |

## Flux des données

1. L'utilisateur règle ses paramètres et choisit un profil → POST `/api/sessions`
2. Démarrage → POST `/api/sessions/{id}/start` → `SessionManager` crée une boucle async
3. La boucle de simulation incrémente le temps simulation, fait avancer la
   batterie, le moteur et l'aéro à chaque tick et publie une `TelemetryFrame`
4. Le WebSocket `/ws/sessions/{id}` est abonné à la session et pousse chaque
   frame vers le frontend
5. Le frontend agrège les frames, alimente les graphiques et les KPI
6. À la fin / sur action utilisateur → POST `/api/sessions/{id}/persist`
   sauve la session dans SQLite ; GET `/api/sessions/{id}/export` télécharge
   un JSON complet.

## Choix techniques

- **FastAPI** : ergonomie, validation Pydantic native, OpenAPI gratuit.
- **WebSocket** : flux temps réel sans polling (cadence configurable).
- **NumPy / SciPy** : calculs vectorisés et interpolations physiques.
- **SQLite via aiosqlite** : zéro dépendance externe, suffisant pour un prototype.
- **Vite + Tailwind** : démarrage rapide, design tokens centralisés.
- **Recharts** : graphiques déclaratifs, animations désactivables pour
  performance temps réel.
