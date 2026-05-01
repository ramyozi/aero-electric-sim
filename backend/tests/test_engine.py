"""Tests d'intégration du moteur de simulation."""

import pytest

from app.models.schemas import SimulationParams
from app.simulation.engine import SimulationEngine


def test_simulation_avance_dans_le_temps():
    eng = SimulationEngine(SimulationParams(profile_id="demo"))
    f1 = eng.step(0.5)
    f2 = eng.step(0.5)
    assert f2.t > f1.t


def test_soc_diminue_au_cours_du_temps():
    eng = SimulationEngine(SimulationParams(profile_id="demo"))
    soc_init = eng.battery.state.soc
    for _ in range(200):
        eng.step(0.5)
    assert eng.battery.state.soc < soc_init


def test_phase_change_au_fil_du_profil():
    eng = SimulationEngine(SimulationParams(profile_id="demo"))
    phases = set()
    for _ in range(800):
        f = eng.step(0.5)
        phases.add(f.phase)
    assert len(phases) >= 3


def test_energie_consommee_est_positive():
    eng = SimulationEngine(SimulationParams(profile_id="demo"))
    for _ in range(50):
        eng.step(1.0)
    assert eng.battery.state.energy_consumed_kwh > 0


def test_run_termine_avant_duree_totale_si_batterie_vide():
    params = SimulationParams(profile_id="endurance")
    params.battery.capacity_kwh = 0.5
    eng = SimulationEngine(params)
    frames = list(eng.run(dt_s=1.0))
    assert eng.battery.state.soc <= 0.05
    assert len(frames) > 0
