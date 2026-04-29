"""Tests unitaires du modèle batterie."""

import pytest

from app.models.schemas import BatteryParams
from app.simulation.battery import Battery, open_circuit_voltage


def test_ocv_monotone_avec_soc():
    nv = 400.0
    voltages = [open_circuit_voltage(nv, soc) for soc in [0.0, 0.2, 0.5, 0.8, 1.0]]
    assert voltages == sorted(voltages)


def test_decharge_diminue_soc():
    bat = Battery(BatteryParams(capacity_kwh=10.0, initial_soc=1.0))
    initial_soc = bat.state.soc
    for _ in range(60):
        bat.step(power_demand_w=5_000.0, dt_s=1.0)
    assert bat.state.soc < initial_soc
    assert bat.state.soc > 0.0


def test_aucune_puissance_n_altere_pas_soc():
    bat = Battery(BatteryParams(capacity_kwh=20.0))
    soc0 = bat.state.soc
    bat.step(power_demand_w=0.0, dt_s=10.0)
    assert bat.state.soc == pytest.approx(soc0, abs=1e-9)


def test_pertes_joule_chauffent_la_batterie():
    bat = Battery(BatteryParams(initial_temp_c=20.0, internal_resistance_ohm=0.1))
    for _ in range(120):
        bat.step(power_demand_w=80_000.0, dt_s=1.0)
    assert bat.state.temperature_c > 20.0


def test_reset_remet_etat_initial():
    bat = Battery(BatteryParams(initial_soc=0.9))
    for _ in range(30):
        bat.step(power_demand_w=10_000.0, dt_s=1.0)
    assert bat.state.soc < 0.9
    bat.reset()
    assert bat.state.soc == pytest.approx(0.9)


def test_refroidissement_passif():
    bat = Battery(BatteryParams(initial_temp_c=60.0))
    for _ in range(600):
        bat.cool(ambient_c=15.0, dt_s=1.0)
    assert bat.state.temperature_c < 60.0
