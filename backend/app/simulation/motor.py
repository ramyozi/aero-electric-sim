"""Modèle moteur électrique BLDC + onduleur.

Hypothèses :
- Rendement variable selon le taux de charge (cartographie simplifiée).
- Régime proportionnel à la tension d'alimentation et à kV.
- Modèle thermique de premier ordre (capacité + dissipation linéaire).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from app.models.schemas import MotorParams


# Cartographie simplifiée rendement = f(charge%)
_LOAD_POINTS = np.array([0.0, 0.10, 0.25, 0.50, 0.75, 1.00, 1.10])
_EFF_FACTOR = np.array([0.55, 0.78, 0.90, 0.99, 0.97, 0.93, 0.86])


def efficiency_at_load(base_efficiency: float, load_fraction: float) -> float:
    factor = float(np.interp(np.clip(load_fraction, 0.0, 1.1),
                              _LOAD_POINTS, _EFF_FACTOR))
    return float(np.clip(base_efficiency * factor, 0.05, 0.99))


@dataclass
class MotorState:
    power_mech_w: float
    power_elec_w: float
    torque_nm: float
    rpm: float
    efficiency: float
    temperature_c: float


class Motor:
    """Moteur + onduleur, vue système."""

    THERMAL_CAPACITY_J_PER_K = 18_000.0  # moteur ~60 kg + carter alu
    THERMAL_LOSS_W_PER_K = 220.0         # refroidissement liquide ~aérospatial

    def __init__(self, params: MotorParams):
        self.params = params
        self._temp = params.initial_temp_c
        self._last_eff = params.base_efficiency
        self._last_rpm = 0.0
        self._last_torque = 0.0

    def reset(self) -> None:
        self._temp = self.params.initial_temp_c
        self._last_eff = self.params.base_efficiency
        self._last_rpm = 0.0
        self._last_torque = 0.0

    def required_electrical_power(
        self,
        mechanical_power_w: float,
        bus_voltage_v: float,
        dt_s: float,
        ambient_c: float,
    ) -> MotorState:
        """Étant donnée la puissance mécanique requise et la tension bus,
        retourne l'état moteur (puissance élec demandée, couple, rpm, T°)."""

        max_w = self.params.max_power_kw * 1000.0
        p_mech = max(0.0, min(mechanical_power_w, max_w))
        load = p_mech / max(max_w, 1.0)
        eff = efficiency_at_load(self.params.base_efficiency, load)
        p_elec = p_mech / eff if eff > 0 else 0.0

        rpm = self.params.kv_rpm_per_volt * bus_voltage_v * (load ** 0.5)
        omega = rpm * 2.0 * np.pi / 60.0
        torque = p_mech / omega if omega > 1e-3 else 0.0

        # Bilan thermique
        losses_w = max(p_elec - p_mech, 0.0)
        cooling_w = self.THERMAL_LOSS_W_PER_K * (self._temp - ambient_c)
        net_w = losses_w - cooling_w
        d_temp = net_w * dt_s / self.THERMAL_CAPACITY_J_PER_K
        self._temp += d_temp

        self._last_eff = eff
        self._last_rpm = rpm
        self._last_torque = torque

        return MotorState(
            power_mech_w=p_mech,
            power_elec_w=p_elec,
            torque_nm=torque,
            rpm=rpm,
            efficiency=eff,
            temperature_c=self._temp,
        )
