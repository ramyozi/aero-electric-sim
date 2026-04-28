"""Schémas Pydantic partagés entre l'API et le moteur de simulation."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class FlightPhase(str, Enum):
    TAXI = "taxi"
    TAKEOFF = "takeoff"
    CLIMB = "climb"
    CRUISE = "cruise"
    DESCENT = "descent"
    APPROACH = "approach"
    LANDING = "landing"


class BatteryParams(BaseModel):
    capacity_kwh: float = Field(80.0, gt=0, description="Capacité utile en kWh")
    nominal_voltage_v: float = Field(400.0, gt=0)
    internal_resistance_ohm: float = Field(0.05, ge=0)
    initial_soc: float = Field(1.0, ge=0, le=1, description="State of charge initial")
    initial_temp_c: float = Field(20.0)
    mass_kg: float = Field(420.0, gt=0)


class MotorParams(BaseModel):
    max_power_kw: float = Field(180.0, gt=0)
    base_efficiency: float = Field(0.94, gt=0, le=1)
    kv_rpm_per_volt: float = Field(8.5, gt=0)
    initial_temp_c: float = Field(20.0)


class AircraftParams(BaseModel):
    name: str = "AURA-LE1"
    mass_kg: float = Field(1500.0, gt=0)
    wing_area_m2: float = Field(15.0, gt=0)
    cd0: float = Field(0.026, gt=0)
    aspect_ratio: float = Field(9.0, gt=0)
    oswald: float = Field(0.85, gt=0, le=1)
    propeller_efficiency: float = Field(0.83, gt=0, le=1)


class FlightProfileSegment(BaseModel):
    phase: FlightPhase
    duration_s: float = Field(..., gt=0)
    target_speed_kts: float = Field(..., gt=0)
    target_altitude_m: float = Field(..., ge=0)
    throttle: float = Field(..., ge=0, le=1)


class FlightProfile(BaseModel):
    name: str
    description: str = ""
    segments: list[FlightProfileSegment]


class SimulationParams(BaseModel):
    aircraft: AircraftParams = AircraftParams()
    battery: BatteryParams = BatteryParams()
    motor: MotorParams = MotorParams()
    profile_id: str = "cruise_short"
    ambient_temp_c: float = 15.0
    tick_hz: float = Field(10.0, gt=0, le=60)


class TelemetryFrame(BaseModel):
    t: float = Field(..., description="Temps simulation (s)")
    phase: FlightPhase
    altitude_m: float
    speed_kts: float
    throttle: float
    power_required_kw: float
    power_delivered_kw: float
    motor_torque_nm: float
    motor_rpm: float
    motor_efficiency: float
    motor_temp_c: float
    battery_soc: float
    battery_voltage_v: float
    battery_current_a: float
    battery_temp_c: float
    energy_consumed_kwh: float
    range_remaining_km: float
    endurance_remaining_min: float


class SimulationStatus(str, Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    FINISHED = "finished"
    ERROR = "error"


class SessionInfo(BaseModel):
    id: str
    created_at: datetime
    profile_id: str
    status: SimulationStatus
    duration_s: float
    energy_consumed_kwh: float


class SimulationCommand(BaseModel):
    action: Literal["start", "pause", "resume", "stop", "reset"]
    params: SimulationParams | None = None
