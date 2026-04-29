"""Modèle batterie Lithium-Ion.

Hypothèses :
- Pack vu comme une cellule équivalente : tension nominale et résistance interne.
- Courbe OCV(SoC) approximée par interpolation linéaire sur points typiques NMC.
- Pertes Joule dissipées en chaleur.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from app.models.schemas import BatteryParams


# Courbe OCV typique d'une cellule Li-Ion NMC normalisée (0..1).
# Multipliée par la tension nominale pour obtenir l'OCV pack.
_SOC_POINTS = np.array([0.0, 0.05, 0.10, 0.20, 0.40, 0.60, 0.80, 0.95, 1.0])
_OCV_RATIO = np.array([0.78, 0.85, 0.89, 0.93, 0.97, 1.00, 1.04, 1.07, 1.09])


def open_circuit_voltage(nominal_voltage: float, soc: float) -> float:
    soc = float(np.clip(soc, 0.0, 1.0))
    ratio = float(np.interp(soc, _SOC_POINTS, _OCV_RATIO))
    return nominal_voltage * ratio


@dataclass
class BatteryState:
    soc: float
    voltage_v: float
    current_a: float
    temperature_c: float
    energy_consumed_kwh: float


class Battery:
    """Modèle batterie pack-niveau, intégration explicite (Euler)."""

    def __init__(self, params: BatteryParams):
        self.params = params
        self.capacity_wh = params.capacity_kwh * 1000.0
        self._soc = params.initial_soc
        self._temp = params.initial_temp_c
        self._energy_used_wh = 0.0
        self._last_current = 0.0
        self._last_voltage = open_circuit_voltage(
            params.nominal_voltage_v, params.initial_soc
        )

    @property
    def state(self) -> BatteryState:
        return BatteryState(
            soc=self._soc,
            voltage_v=self._last_voltage,
            current_a=self._last_current,
            temperature_c=self._temp,
            energy_consumed_kwh=self._energy_used_wh / 1000.0,
        )

    def reset(self) -> None:
        self._soc = self.params.initial_soc
        self._temp = self.params.initial_temp_c
        self._energy_used_wh = 0.0
        self._last_current = 0.0
        self._last_voltage = open_circuit_voltage(
            self.params.nominal_voltage_v, self._soc
        )

    def step(self, power_demand_w: float, dt_s: float) -> BatteryState:
        """Avance d'un pas de temps en fournissant la puissance demandée.

        Renvoie l'état à jour. La puissance dissipée par effet Joule est
        retournée via le champ température (mise à jour grossière).
        """
        if dt_s <= 0:
            return self.state

        ocv = open_circuit_voltage(self.params.nominal_voltage_v, self._soc)
        r = max(self.params.internal_resistance_ohm, 1e-4)

        # Résolution de p = U*I avec U = ocv - R*I  =>  R*I^2 - ocv*I + p = 0
        p = max(power_demand_w, 0.0)
        disc = ocv * ocv - 4.0 * r * p
        if disc < 0:
            # Saturation : limiter à la puissance maximale extractible.
            current = ocv / (2.0 * r)
            voltage = ocv - r * current
            delivered_w = voltage * current
        else:
            current = (ocv - np.sqrt(disc)) / (2.0 * r)
            voltage = ocv - r * current
            delivered_w = voltage * current

        # Energie soutirée (côté batterie, hors pertes internes côté charge).
        wh_drawn = delivered_w * (dt_s / 3600.0)
        joule_wh = (current ** 2) * r * (dt_s / 3600.0)

        self._energy_used_wh += wh_drawn + joule_wh
        self._soc = max(0.0, self._soc - (wh_drawn + joule_wh) / self.capacity_wh)

        # Échauffement simplifié : 1 Wh perdu => +0.005 °C par kg de pack.
        delta_t = (joule_wh / max(self.params.mass_kg, 1.0)) * 5.0
        self._temp += delta_t

        self._last_current = current
        self._last_voltage = voltage
        return self.state

    def cool(self, ambient_c: float, dt_s: float, k: float = 0.002) -> None:
        """Refroidissement passif vers température ambiante."""
        self._temp += -k * (self._temp - ambient_c) * dt_s
