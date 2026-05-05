# Conception

## Objectif

Banc d'analyse et de visualisation de la chaîne propulsive électrique d'un
avion léger, utilisable :

- pour explorer un point de fonctionnement (capacité batterie, puissance
  moteur, profil de mission) ;
- comme support de discussion technique (ingénierie système / R&D) ;
- comme prototype d'IHM type cockpit ingénieur.

## Hypothèses physiques

| Bloc | Modèle |
|---|---|
| Atmosphère | ISA simplifiée (troposphère, T-grad. linéaire) |
| Aérodynamique | Polaire parabolique `CD = CD0 + CL² / (π·AR·e)` |
| Hélice | Rendement constant (paramétrable) |
| Moteur | Cartographie rendement = f(charge%) + thermique 1er ordre |
| Onduleur | Inclus dans le rendement moteur (pas de modèle séparé) |
| Batterie | Pack équivalent : OCV(SoC) interpolée, R interne, pertes Joule |
| Thermique batterie | Modèle scalaire avec refroidissement passif |

## Diagramme système

```mermaid
flowchart LR
    Profil[Profil mission] --> Engine
    Avion[Aircraft params] --> Aero
    Aero[Aérodynamique] -->|P_mech| Engine
    Engine[Moteur de simulation] --> Motor[Moteur électrique]
    Motor -->|P_elec| Battery
    Battery[Batterie Li-Ion] --> Engine
    Engine --> Frame[TelemetryFrame]
    Frame --> Session[SessionManager]
    Session -->|WS| UI[Dashboard]
    Session -->|persist| DB[(SQLite)]
```

## Diagramme de séquence

```mermaid
sequenceDiagram
    participant UI as Frontend
    participant API as FastAPI
    participant SM as SessionManager
    participant SE as SimulationEngine

    UI->>API: POST /api/sessions (params)
    API->>SM: create(params)
    SM-->>API: session id
    API-->>UI: id

    UI->>API: POST /api/sessions/{id}/start
    API->>SM: start(id)
    SM->>SE: spawn loop async

    UI->>API: WS /ws/sessions/{id}
    API->>SM: subscribe

    loop tick = 1/tick_hz
        SE->>SE: step(dt)
        SE-->>SM: TelemetryFrame
        SM-->>UI: WS message (JSON)
    end

    UI->>API: POST /api/sessions/{id}/persist
    API->>SM: snapshot
    SM->>API: payload
    API->>API: save_session() → SQLite
```

## Boucle de simulation

```mermaid
flowchart TD
    A[Start] --> B[Lecture segment courant]
    B --> C[Interp altitude / vitesse]
    C --> D[Calcul P_mech aéro]
    D --> E[Calcul P_elec moteur + η + T°]
    E --> F[Mise à jour batterie : SoC, U, I, T°]
    F --> G[EMA puissance moyenne]
    G --> H[Endurance = energie / P_avg]
    H --> I[Build TelemetryFrame]
    I --> J{SoC > 0 et t < T_total ?}
    J -- oui --> B
    J -- non --> K[Stop]
```

## Découpage des modules

- **Pure / sans état partagé** : `aero`, `flight_profile`
- **Stateful déterministe** : `battery`, `motor`, `engine`
- **Stateful asynchrone** : `session_manager`
- **I/O** : `api/*`, `core/database`, `services/exporter`

Cette séparation permet de tester chaque couche indépendamment et de
remplacer un modèle (ex. batterie LFP, moteur PMSM) sans toucher au reste.

## Limites connues

- Pas de modèle d'onduleur séparé (rendement agrégé moteur).
- Refroidissement batterie passif uniquement.
- Pas d'effet du vent ni de variation de masse en mission.
- Le moteur n'a pas de modèle de fatigue / de limite courant onduleur.
