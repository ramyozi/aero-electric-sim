import {
  Area,
  AreaChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { TelemetryFrame } from "../types";

interface Props {
  frames: TelemetryFrame[];
}

const AXIS = { stroke: "#475569", fontSize: 11 };
const GRID = { stroke: "#1f2a36" };

function downsample<T>(arr: T[], max: number): T[] {
  if (arr.length <= max) return arr;
  const step = Math.ceil(arr.length / max);
  return arr.filter((_, i) => i % step === 0);
}

const tooltipStyle = {
  background: "#10161e",
  border: "1px solid #1f2a36",
  borderRadius: 8,
  fontSize: 12,
};

export function PowerChart({ frames }: Props) {
  const data = downsample(
    frames.map((f) => ({
      t: Math.round(f.t),
      demandee: +f.power_required_kw.toFixed(2),
      fournie: +f.power_delivered_kw.toFixed(2),
    })),
    600
  );
  return (
    <section className="panel">
      <header className="panel-header">
        <span>Puissance</span>
        <span className="text-slate-500 normal-case">kW vs temps</span>
      </header>
      <div className="px-2 py-2 h-56">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data}>
            <CartesianGrid {...GRID} strokeDasharray="3 3" />
            <XAxis dataKey="t" {...AXIS} unit="s" />
            <YAxis {...AXIS} />
            <Tooltip contentStyle={tooltipStyle} labelStyle={{ color: "#94a3b8" }} />
            <Legend wrapperStyle={{ fontSize: 11 }} />
            <Line
              dataKey="demandee"
              name="Demandée"
              stroke="#f59e0b"
              strokeWidth={1.6}
              dot={false}
              isAnimationActive={false}
            />
            <Line
              dataKey="fournie"
              name="Fournie (élec)"
              stroke="#3da9fc"
              strokeWidth={1.6}
              dot={false}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}

export function EnergyChart({ frames }: Props) {
  const data = downsample(
    frames.map((f) => ({
      t: Math.round(f.t),
      soc: +(f.battery_soc * 100).toFixed(2),
      kwh: +f.energy_consumed_kwh.toFixed(3),
    })),
    600
  );
  return (
    <section className="panel">
      <header className="panel-header">
        <span>Énergie & SoC</span>
        <span className="text-slate-500 normal-case">% / kWh</span>
      </header>
      <div className="px-2 py-2 h-56">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data}>
            <defs>
              <linearGradient id="grad-soc" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#22c55e" stopOpacity={0.45} />
                <stop offset="100%" stopColor="#22c55e" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="grad-kwh" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#3da9fc" stopOpacity={0.4} />
                <stop offset="100%" stopColor="#3da9fc" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid {...GRID} strokeDasharray="3 3" />
            <XAxis dataKey="t" {...AXIS} unit="s" />
            <YAxis yAxisId="left" {...AXIS} domain={[0, 100]} unit="%" />
            <YAxis yAxisId="right" orientation="right" {...AXIS} />
            <Tooltip contentStyle={tooltipStyle} labelStyle={{ color: "#94a3b8" }} />
            <Legend wrapperStyle={{ fontSize: 11 }} />
            <Area
              yAxisId="left"
              dataKey="soc"
              name="SoC"
              stroke="#22c55e"
              fill="url(#grad-soc)"
              isAnimationActive={false}
            />
            <Area
              yAxisId="right"
              dataKey="kwh"
              name="Énergie (kWh)"
              stroke="#3da9fc"
              fill="url(#grad-kwh)"
              isAnimationActive={false}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}

export function TempChart({ frames }: Props) {
  const data = downsample(
    frames.map((f) => ({
      t: Math.round(f.t),
      moteur: +f.motor_temp_c.toFixed(1),
      batterie: +f.battery_temp_c.toFixed(1),
    })),
    600
  );
  return (
    <section className="panel">
      <header className="panel-header">
        <span>Températures</span>
        <span className="text-slate-500 normal-case">°C</span>
      </header>
      <div className="px-2 py-2 h-56">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data}>
            <CartesianGrid {...GRID} strokeDasharray="3 3" />
            <XAxis dataKey="t" {...AXIS} unit="s" />
            <YAxis {...AXIS} unit="°" />
            <Tooltip contentStyle={tooltipStyle} labelStyle={{ color: "#94a3b8" }} />
            <Legend wrapperStyle={{ fontSize: 11 }} />
            <Line
              dataKey="moteur"
              name="Moteur"
              stroke="#ef4444"
              strokeWidth={1.6}
              dot={false}
              isAnimationActive={false}
            />
            <Line
              dataKey="batterie"
              name="Batterie"
              stroke="#f59e0b"
              strokeWidth={1.6}
              dot={false}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}

export function AltitudeChart({ frames }: Props) {
  const data = downsample(
    frames.map((f) => ({
      t: Math.round(f.t),
      alt: Math.round(f.altitude_m),
      v: Math.round(f.speed_kts),
    })),
    600
  );
  return (
    <section className="panel">
      <header className="panel-header">
        <span>Altitude & vitesse</span>
        <span className="text-slate-500 normal-case">m / kt</span>
      </header>
      <div className="px-2 py-2 h-56">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data}>
            <CartesianGrid {...GRID} strokeDasharray="3 3" />
            <XAxis dataKey="t" {...AXIS} unit="s" />
            <YAxis yAxisId="left" {...AXIS} unit="m" />
            <YAxis
              yAxisId="right"
              orientation="right"
              {...AXIS}
              unit="kt"
            />
            <Tooltip contentStyle={tooltipStyle} labelStyle={{ color: "#94a3b8" }} />
            <Legend wrapperStyle={{ fontSize: 11 }} />
            <Line
              yAxisId="left"
              dataKey="alt"
              name="Altitude"
              stroke="#3da9fc"
              strokeWidth={1.6}
              dot={false}
              isAnimationActive={false}
            />
            <Line
              yAxisId="right"
              dataKey="v"
              name="Vitesse"
              stroke="#a78bfa"
              strokeWidth={1.6}
              dot={false}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}
