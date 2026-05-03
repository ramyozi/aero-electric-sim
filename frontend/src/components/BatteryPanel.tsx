import type { TelemetryFrame } from "../types";

interface Props {
  frame: TelemetryFrame | null;
}

function fmt(n: number | undefined, d = 1) {
  return n !== undefined && Number.isFinite(n) ? n.toFixed(d) : "—";
}

function socColor(soc: number): string {
  if (soc > 0.5) return "bg-signal-ok";
  if (soc > 0.2) return "bg-signal-warn";
  return "bg-signal-err";
}

export function BatteryPanel({ frame }: Props) {
  const soc = frame?.battery_soc ?? 0;
  return (
    <section className="panel">
      <header className="panel-header">
        <span>Batterie</span>
        <span className="font-mono text-slate-500 normal-case">
          {fmt(frame?.battery_voltage_v, 1)} V · {fmt(frame?.battery_current_a, 1)} A
        </span>
      </header>
      <div className="p-4 space-y-4">
        <div>
          <div className="flex items-baseline justify-between mb-1.5">
            <span className="metric-sub">SoC</span>
            <span className="metric">{fmt(soc * 100, 1)} %</span>
          </div>
          <div className="bar">
            <div
              className={`fill ${socColor(soc)}`}
              style={{ width: `${Math.max(0, Math.min(100, soc * 100))}%` }}
            />
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div>
            <div className="metric-sub">Tension pack</div>
            <div className="metric">{fmt(frame?.battery_voltage_v, 1)} V</div>
          </div>
          <div>
            <div className="metric-sub">Courant</div>
            <div className="metric">{fmt(frame?.battery_current_a, 1)} A</div>
          </div>
          <div>
            <div className="metric-sub">Température</div>
            <div className="metric">{fmt(frame?.battery_temp_c, 1)} °C</div>
          </div>
          <div>
            <div className="metric-sub">Énergie consommée</div>
            <div className="metric">
              {fmt(frame?.energy_consumed_kwh, 2)} kWh
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
