"""Profils de mission prédéfinis."""

from __future__ import annotations

from app.models.schemas import FlightPhase, FlightProfile, FlightProfileSegment


def _seg(phase: FlightPhase, dur: float, kts: float, alt: float, thr: float) -> FlightProfileSegment:
    return FlightProfileSegment(
        phase=phase,
        duration_s=dur,
        target_speed_kts=kts,
        target_altitude_m=alt,
        throttle=thr,
    )


PROFILES: dict[str, FlightProfile] = {
    "cruise_short": FlightProfile(
        name="Mission de croisière courte",
        description="Tour de piste + croisière 20 min à 1500 m",
        segments=[
            _seg(FlightPhase.TAXI, 90, 15, 0, 0.10),
            _seg(FlightPhase.TAKEOFF, 30, 65, 50, 1.00),
            _seg(FlightPhase.CLIMB, 240, 80, 1500, 0.85),
            _seg(FlightPhase.CRUISE, 1200, 110, 1500, 0.55),
            _seg(FlightPhase.DESCENT, 240, 95, 300, 0.30),
            _seg(FlightPhase.APPROACH, 120, 75, 100, 0.40),
            _seg(FlightPhase.LANDING, 60, 60, 0, 0.20),
            _seg(FlightPhase.TAXI, 90, 15, 0, 0.10),
        ],
    ),
    "training": FlightProfile(
        name="Mission de formation",
        description="Tour de piste prolongé pour entraînement",
        segments=[
            _seg(FlightPhase.TAXI, 60, 15, 0, 0.10),
            _seg(FlightPhase.TAKEOFF, 30, 65, 50, 1.00),
            _seg(FlightPhase.CLIMB, 180, 75, 800, 0.80),
            _seg(FlightPhase.CRUISE, 600, 95, 800, 0.50),
            _seg(FlightPhase.DESCENT, 180, 80, 200, 0.30),
            _seg(FlightPhase.APPROACH, 90, 70, 100, 0.40),
            _seg(FlightPhase.LANDING, 45, 60, 0, 0.20),
        ],
    ),
    "endurance": FlightProfile(
        name="Mission longue endurance",
        description="Croisière économique 60 min",
        segments=[
            _seg(FlightPhase.TAXI, 60, 15, 0, 0.10),
            _seg(FlightPhase.TAKEOFF, 25, 65, 50, 1.00),
            _seg(FlightPhase.CLIMB, 300, 75, 2000, 0.80),
            _seg(FlightPhase.CRUISE, 3000, 90, 2000, 0.45),
            _seg(FlightPhase.DESCENT, 360, 85, 200, 0.25),
            _seg(FlightPhase.APPROACH, 120, 70, 100, 0.40),
            _seg(FlightPhase.LANDING, 60, 60, 0, 0.20),
        ],
    ),
    "demo": FlightProfile(
        name="Démonstration courte",
        description="Profil court pour tests rapides",
        segments=[
            _seg(FlightPhase.TAXI, 30, 15, 0, 0.10),
            _seg(FlightPhase.TAKEOFF, 20, 65, 50, 1.00),
            _seg(FlightPhase.CLIMB, 60, 80, 500, 0.85),
            _seg(FlightPhase.CRUISE, 180, 100, 500, 0.55),
            _seg(FlightPhase.DESCENT, 60, 90, 100, 0.30),
            _seg(FlightPhase.LANDING, 30, 60, 0, 0.20),
        ],
    ),
}


def list_profiles() -> list[dict]:
    return [
        {
            "id": pid,
            "name": p.name,
            "description": p.description,
            "duration_s": sum(s.duration_s for s in p.segments),
        }
        for pid, p in PROFILES.items()
    ]


def get_profile(profile_id: str) -> FlightProfile:
    if profile_id not in PROFILES:
        raise KeyError(f"Profil inconnu : {profile_id}")
    return PROFILES[profile_id]
