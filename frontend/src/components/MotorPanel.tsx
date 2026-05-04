import type { TelemetryFrame } from "../types";

interface Props {
  frame: TelemetryFrame | null;
}

function fmt(n: number | undefined, d = 1) {
  return n !== undefined && Number.isFinite(n) ? n.toFixed(d) : "—";
}

export function MotorPanel({ frame }: Props) {
  const eff = frame?.motor_efficiency ?? 0;
  return (
    <section className="panel">
      <header className="panel-header">
        <span>Moteur électrique</span>
        <span className="font-mono text-slate-500 normal-case">
          {fmt(frame?.motor_rpm, 0)} rpm
        </span>
      </header>
      <div className="p-4 space-y-4">
        <div>
          <div className="flex items-baseline justify-between mb-1.5">
            <span className="metric-sub">Rendement</span>
            <span className="metric">{fmt(eff * 100, 1)} %</span>
          </div>
          <div className="bar">
            <div
              className="fill bg-sky-accent"
              style={{ width: `${Math.max(0, Math.min(100, eff * 100))}%` }}
            />
          </div>
        </div>
        <div className="grid grid-cols-2 gap-3">
          <div>
            <div className="metric-sub">Puissance demandée</div>
            <div className="metric">
              {fmt(frame?.power_required_kw, 1)} kW
            </div>
          </div>
          <div>
            <div className="metric-sub">Puissance fournie</div>
            <div className="metric">
              {fmt(frame?.power_delivered_kw, 1)} kW
            </div>
          </div>
          <div>
            <div className="metric-sub">Couple</div>
            <div className="metric">{fmt(frame?.motor_torque_nm, 0)} N·m</div>
          </div>
          <div>
            <div className="metric-sub">Température</div>
            <div className="metric">{fmt(frame?.motor_temp_c, 1)} °C</div>
          </div>
        </div>
      </div>
    </section>
  );
}
