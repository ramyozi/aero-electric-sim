# API

Spécification OpenAPI complète sur <http://127.0.0.1:8000/docs>
quand le backend tourne. Résumé des principaux endpoints :

## REST

| Méthode | URL | Description |
|---|---|---|
| GET | `/health` | Statut du service |
| GET | `/api/profiles` | Liste des profils de mission |
| GET | `/api/sessions` | Liste des sessions actives |
| POST | `/api/sessions` | Crée une session (corps : `SimulationParams`) |
| GET | `/api/sessions/{id}` | Détails d'une session |
| GET | `/api/sessions/{id}/frames?limit=N` | N dernières frames |
| POST | `/api/sessions/{id}/start` | Démarre la boucle |
| POST | `/api/sessions/{id}/pause` | Met en pause |
| POST | `/api/sessions/{id}/resume` | Reprend |
| POST | `/api/sessions/{id}/stop` | Stoppe |
| POST | `/api/sessions/{id}/reset` | Réinitialise (efface les frames) |
| DELETE | `/api/sessions/{id}` | Supprime |
| GET | `/api/sessions/{id}/export` | JSON complet (téléchargement) |
| POST | `/api/sessions/{id}/persist` | Sauve dans l'historique SQLite |
| GET | `/api/history` | Historique persisté |
| GET | `/api/history/{id}` | Détail d'une session sauvegardée |

## WebSocket

`GET ws://.../ws/sessions/{id}`

Envoie en flux continu des `TelemetryFrame` au format JSON :

```json
{
  "t": 12.4,
  "phase": "cruise",
  "altitude_m": 1500.0,
  "speed_kts": 110.0,
  "throttle": 0.55,
  "power_required_kw": 64.2,
  "power_delivered_kw": 68.6,
  "motor_torque_nm": 312.5,
  "motor_rpm": 2080.0,
  "motor_efficiency": 0.935,
  "motor_temp_c": 41.2,
  "battery_soc": 0.87,
  "battery_voltage_v": 416.4,
  "battery_current_a": 164.8,
  "battery_temp_c": 24.1,
  "energy_consumed_kwh": 8.2,
  "range_remaining_km": 138.5,
  "endurance_remaining_min": 75.6
}
```

À la connexion, les ~50 dernières frames sont rejouées pour permettre
au client de reconstruire un historique partiel.

## SimulationParams (entrée)

```json
{
  "aircraft": {
    "name": "AURA-LE1",
    "mass_kg": 1500,
    "wing_area_m2": 15,
    "cd0": 0.026,
    "aspect_ratio": 9,
    "oswald": 0.85,
    "propeller_efficiency": 0.83
  },
  "battery": {
    "capacity_kwh": 80,
    "nominal_voltage_v": 400,
    "internal_resistance_ohm": 0.05,
    "initial_soc": 1.0,
    "initial_temp_c": 20,
    "mass_kg": 420
  },
  "motor": {
    "max_power_kw": 180,
    "base_efficiency": 0.94,
    "kv_rpm_per_volt": 8.5,
    "initial_temp_c": 20
  },
  "profile_id": "cruise_short",
  "ambient_temp_c": 15,
  "tick_hz": 10
}
```
