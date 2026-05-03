import type { TelemetryFrame } from "../types";

const PHASE_LABELS: Record<string, string> = {
  taxi: "Roulage",
  takeoff: "Décollage",
  climb: "Montée",
  cruise: "Croisière",
  descent: "Descente",
  approach: "Approche",
  landing: "Atterrissage",
};

interface Props {
  frame: TelemetryFrame | null;
}

function fmt(n: number, d = 1) {
  return Number.isFinite(n) ? n.toFixed(d) : "—";
}

function timeMMSS(t: number) {
  const m = Math.floor(t / 60);
  const s = Math.floor(t % 60);
  return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`;
}

export function KPIBar({ frame }: Props) {
  const items = [
    { label: "Phase", value: frame ? PHASE_LABELS[frame.phase] ?? frame.phase : "—" },
    { label: "Temps mission", value: frame ? timeMMSS(frame.t) : "—" },
    { label: "Altitude", value: frame ? `${fmt(frame.altitude_m, 0)} m` : "—" },
    { label: "Vitesse", value: frame ? `${fmt(frame.speed_kts, 0)} kt` : "—" },
    {
      label: "Manette",
      value: frame ? `${fmt(frame.throttle * 100, 0)} %` : "—",
    },
    {
      label: "Énergie",
      value: frame ? `${fmt(frame.energy_consumed_kwh, 2)} kWh` : "—",
    },
    {
      label: "Autonomie restante",
      value: frame ? `${fmt(frame.endurance_remaining_min, 0)} min` : "—",
    },
    {
      label: "Distance restante",
      value: frame ? `${fmt(frame.range_remaining_km, 0)} km` : "—",
    },
  ];

  return (
    <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-px bg-ink-600 border border-ink-600 rounded-xl overflow-hidden">
      {items.map((it) => (
        <div key={it.label} className="bg-ink-800 px-4 py-3">
          <div className="metric-sub">{it.label}</div>
          <div className="metric mt-0.5">{it.value}</div>
        </div>
      ))}
    </div>
  );
}
