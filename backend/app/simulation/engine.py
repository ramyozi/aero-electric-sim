"""Moteur de simulation : assemble batterie + moteur + aéro selon un profil."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Iterator

from app.models.schemas import (
    FlightPhase,
    FlightProfile,
    SimulationParams,
    TelemetryFrame,
)
from app.simulation import aero
from app.simulation.battery import Battery
from app.simulation.flight_profile import get_profile
from app.simulation.motor import Motor


KTS_TO_MS = 0.514444


@dataclass
class _SegmentRuntime:
    start_t: float
    end_t: float
    start_alt: float
    end_alt: float
    start_speed: float
    end_speed: float
    phase: FlightPhase
    throttle: float


def _build_runtime(profile: FlightProfile) -> list[_SegmentRuntime]:
    segments = []
    t = 0.0
    prev_alt = 0.0
    prev_speed = 0.0
    for seg in profile.segments:
        segments.append(
            _SegmentRuntime(
                start_t=t,
                end_t=t + seg.duration_s,
                start_alt=prev_alt,
                end_alt=seg.target_altitude_m,
                start_speed=prev_speed,
                end_speed=seg.target_speed_kts,
                phase=seg.phase,
                throttle=seg.throttle,
            )
        )
        prev_alt = seg.target_altitude_m
        prev_speed = seg.target_speed_kts
        t += seg.duration_s
    return segments


def _interp(t: float, seg: _SegmentRuntime, a: float, b: float) -> float:
    span = max(seg.end_t - seg.start_t, 1e-6)
    frac = (t - seg.start_t) / span
    return a + (b - a) * frac


@dataclass
class SimulationEngine:
    params: SimulationParams
    profile: FlightProfile = field(init=False)
    battery: Battery = field(init=False)
    motor: Motor = field(init=False)
    _segments: list[_SegmentRuntime] = field(init=False)
    _t: float = 0.0

    def __post_init__(self) -> None:
        self.profile = get_profile(self.params.profile_id)
        self._segments = _build_runtime(self.profile)
        self.battery = Battery(self.params.battery)
        self.motor = Motor(self.params.motor)
        self._t = 0.0
        # Moyenne glissante de la puissance électrique (kW) pour stabiliser
        # l'estimation d'autonomie (l'instantané oscille trop pour être lisible).
        self._avg_power_kw: float = 0.0

    @property
    def duration_s(self) -> float:
        return self._segments[-1].end_t if self._segments else 0.0

    def reset(self) -> None:
        self.battery.reset()
        self.motor.reset()
        self._t = 0.0
        self._avg_power_kw = 0.0

    def _current_segment(self) -> _SegmentRuntime | None:
        for seg in self._segments:
            if seg.start_t <= self._t < seg.end_t:
                return seg
        return None

    def step(self, dt_s: float) -> TelemetryFrame:
        seg = self._current_segment()
        if seg is None:
            seg = self._segments[-1]
            self._t = seg.end_t

        altitude = _interp(self._t, seg, seg.start_alt, seg.end_alt)
        speed = _interp(self._t, seg, seg.start_speed, seg.end_speed)
        # Vitesse verticale de référence pour la phase
        climb_rate = (seg.end_alt - seg.start_alt) / max(seg.end_t - seg.start_t, 1.0)

        # Puissance mécanique requise par l'avion, modulée par la manette.
        p_required_mech = aero.required_power_w(
            self.params.aircraft, speed, altitude, climb_rate
        )
        # Pendant le roulage la traînée aérodynamique est négligeable :
        # on impose une puissance plate, faible, basée sur la manette.
        # ~3 % de Pmax au ralenti taxi, équivaut à ~5 kW pour un moteur 180 kW.
        if seg.phase == FlightPhase.TAXI:
            p_required_mech = self.params.motor.max_power_kw * 1000.0 * 0.03
        else:
            # On suit la demande mais bornée par la manette.
            p_required_mech = min(
                p_required_mech,
                self.params.motor.max_power_kw * 1000.0 * seg.throttle,
            )

        bus_v = self.battery.state.voltage_v or self.params.battery.nominal_voltage_v
        motor_state = self.motor.required_electrical_power(
            p_required_mech, bus_v, dt_s, self.params.ambient_temp_c
        )

        battery_state = self.battery.step(motor_state.power_elec_w, dt_s)
        self.battery.cool(self.params.ambient_temp_c, dt_s)

        # Estimation autonomie : moyenne mobile exponentielle (τ ≈ 30 s)
        # de la puissance électrique, pour éviter les estimations instables
        # provoquées par les transitions de phase.
        p_now_kw = motor_state.power_elec_w / 1000.0
        if self._avg_power_kw <= 0.0:
            self._avg_power_kw = p_now_kw
        else:
            tau = 30.0
            alpha = 1.0 - math.exp(-dt_s / tau) if dt_s > 0 else 1.0
            self._avg_power_kw += alpha * (p_now_kw - self._avg_power_kw)

        remaining_wh = max(self.battery.capacity_wh * battery_state.soc, 0.0)
        # Garde-fou : si la puissance moyenne est négligeable (idle), on
        # plafonne l'autonomie affichée pour ne pas fournir un nombre absurde.
        avg_kw = max(self._avg_power_kw, 1.0)
        endurance_min = min((remaining_wh / 1000.0) / avg_kw * 60.0, 999.0)

        # Distance restante : on n'extrapole en distance qu'à partir d'une
        # vitesse air significative (sinon l'unité km n'a pas de sens en taxi).
        if seg.phase in (FlightPhase.CRUISE, FlightPhase.CLIMB,
                          FlightPhase.DESCENT, FlightPhase.APPROACH):
            speed_ms = max(speed * KTS_TO_MS, 1.0)
            range_km = (endurance_min * 60.0) * speed_ms / 1000.0
        else:
            range_km = 0.0

        frame = TelemetryFrame(
            t=self._t,
            phase=seg.phase,
            altitude_m=float(altitude),
            speed_kts=float(speed),
            throttle=float(seg.throttle),
            power_required_kw=motor_state.power_mech_w / 1000.0,
            power_delivered_kw=motor_state.power_elec_w / 1000.0,
            motor_torque_nm=motor_state.torque_nm,
            motor_rpm=motor_state.rpm,
            motor_efficiency=motor_state.efficiency,
            motor_temp_c=motor_state.temperature_c,
            battery_soc=battery_state.soc,
            battery_voltage_v=battery_state.voltage_v,
            battery_current_a=battery_state.current_a,
            battery_temp_c=battery_state.temperature_c,
            energy_consumed_kwh=battery_state.energy_consumed_kwh,
            range_remaining_km=range_km,
            endurance_remaining_min=endurance_min,
        )

        self._t += dt_s
        return frame

    def run(self, dt_s: float = 0.1) -> Iterator[TelemetryFrame]:
        while self._t < self.duration_s and self.battery.state.soc > 0.0:
            yield self.step(dt_s)
