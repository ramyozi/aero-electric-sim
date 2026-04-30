"""Tests unitaires moteur électrique."""

import pytest

from app.models.schemas import MotorParams
from app.simulation.motor import Motor, efficiency_at_load


def test_rendement_max_proche_charge_optimale():
    base = 0.95
    eff_50 = efficiency_at_load(base, 0.5)
    eff_5 = efficiency_at_load(base, 0.05)
    eff_100 = efficiency_at_load(base, 1.0)
    assert eff_50 > eff_5
    assert eff_50 > eff_100


def test_puissance_electrique_superieure_mecanique():
    motor = Motor(MotorParams(max_power_kw=100.0))
    state = motor.required_electrical_power(50_000.0, 400.0, dt_s=0.1, ambient_c=15.0)
    assert state.power_elec_w > state.power_mech_w
    assert state.efficiency < 1.0


def test_saturation_puissance_max():
    motor = Motor(MotorParams(max_power_kw=80.0))
    state = motor.required_electrical_power(200_000.0, 400.0, dt_s=0.1, ambient_c=15.0)
    assert state.power_mech_w <= 80_000.0 + 1.0


def test_montee_en_temperature():
    motor = Motor(MotorParams(max_power_kw=100.0, initial_temp_c=20.0))
    for _ in range(3000):
        motor.required_electrical_power(80_000.0, 400.0, dt_s=0.1, ambient_c=15.0)
    assert motor.required_electrical_power(80_000.0, 400.0, 0.1, 15.0).temperature_c > 25.0


def test_rpm_nul_si_aucune_demande():
    motor = Motor(MotorParams())
    state = motor.required_electrical_power(0.0, 400.0, dt_s=0.1, ambient_c=15.0)
    assert state.rpm == pytest.approx(0.0)
    assert state.torque_nm == pytest.approx(0.0)
