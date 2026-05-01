"""Aérodynamique et besoin de poussée pour avion léger.

Modèle polaire parabolique :
    CD = CD0 + CL² / (π · AR · e)
"""

from __future__ import annotations

import math

from app.models.schemas import AircraftParams


KTS_TO_MS = 0.514444
G = 9.80665


def air_density(altitude_m: float) -> float:
    """Modèle ISA simplifié, troposphère uniquement."""
    rho0 = 1.225
    if altitude_m <= 11_000:
        t = 288.15 - 0.0065 * altitude_m
        return rho0 * (t / 288.15) ** 4.256
    return 0.3639


def required_thrust_n(
    aircraft: AircraftParams,
    speed_kts: float,
    altitude_m: float,
    climb_rate_ms: float = 0.0,
) -> float:
    """Poussée nécessaire en vol stabilisé/montée.

    En montée : T = D + W · sin(γ), avec γ ≈ asin(climb_rate / V).
    """
    v = max(speed_kts * KTS_TO_MS, 1.0)
    rho = air_density(altitude_m)
    weight_n = aircraft.mass_kg * G

    cl = (2.0 * weight_n) / (rho * v * v * aircraft.wing_area_m2)
    cd = aircraft.cd0 + (cl * cl) / (math.pi * aircraft.aspect_ratio * aircraft.oswald)
    drag_n = 0.5 * rho * v * v * aircraft.wing_area_m2 * cd

    sin_gamma = max(-1.0, min(1.0, climb_rate_ms / v))
    return drag_n + weight_n * sin_gamma


def required_power_w(
    aircraft: AircraftParams,
    speed_kts: float,
    altitude_m: float,
    climb_rate_ms: float = 0.0,
) -> float:
    """Puissance mécanique à l'arbre (puissance hélice / η_helice)."""
    v = max(speed_kts * KTS_TO_MS, 1.0)
    thrust = required_thrust_n(aircraft, speed_kts, altitude_m, climb_rate_ms)
    p_prop = max(thrust, 0.0) * v
    return p_prop / max(aircraft.propeller_efficiency, 1e-3)
