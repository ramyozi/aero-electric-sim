"""Tests de stabilité de l'estimation d'autonomie."""

import statistics

from app.models.schemas import SimulationParams
from app.simulation.engine import SimulationEngine


def _collect_cruise_samples(profile_id: str = "cruise_short") -> list[float]:
    eng = SimulationEngine(SimulationParams(profile_id=profile_id))
    samples: list[tuple[float, float, float]] = []
    for _ in range(int(eng.duration_s)):
        f = eng.step(1.0)
        if f.phase.value == "cruise":
            samples.append((f.t, f.endurance_remaining_min, f.battery_soc))
    return samples


def test_endurance_stable_apres_convergence_ema():
    samples = _collect_cruise_samples()
    # On laisse 200 s à l'EMA pour converger après l'entrée en croisière.
    stable = [e for (t, e, _) in samples if t > samples[0][0] + 200]
    assert len(stable) >= 60
    # Variation relative faible, l'autonomie ne doit plus osciller fortement.
    sd = statistics.stdev(stable[:60])
    assert sd < 10.0, f"écart-type trop fort : {sd:.1f} min"


def test_distance_nulle_en_taxi():
    eng = SimulationEngine(SimulationParams(profile_id="cruise_short"))
    f = eng.step(1.0)
    assert f.phase.value == "taxi"
    assert f.range_remaining_km == 0.0


def test_endurance_jamais_au_dessus_du_plafond():
    eng = SimulationEngine(SimulationParams(profile_id="demo"))
    for _ in range(50):
        f = eng.step(0.5)
        assert f.endurance_remaining_min <= 999.0


def test_endurance_decroit_apres_convergence():
    """Une fois l'EMA stabilisée, l'autonomie restante doit décroître
    quand le SoC baisse (puissance moyenne ~constante en croisière)."""
    samples = _collect_cruise_samples()
    stable = [(t, e, s) for (t, e, s) in samples if t > samples[0][0] + 200]
    # On compare le premier et le dernier échantillon stables.
    first = stable[0]
    last = stable[-1]
    assert last[2] < first[2], "Le SoC devrait avoir diminué"
    assert last[1] < first[1], (
        f"Autonomie début {first[1]:.1f} min vs fin {last[1]:.1f} min"
    )
