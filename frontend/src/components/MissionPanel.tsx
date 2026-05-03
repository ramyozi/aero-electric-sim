import { useEffect, useState } from "react";
import { api } from "../services/api";
import type { FlightProfileSummary, SimulationParams } from "../types";

interface Props {
  params: SimulationParams;
  onChange: (p: SimulationParams) => void;
  disabled: boolean;
}

export function MissionPanel({ params, onChange, disabled }: Props) {
  const [profiles, setProfiles] = useState<FlightProfileSummary[]>([]);

  useEffect(() => {
    api.profiles().then(setProfiles).catch(() => setProfiles([]));
  }, []);

  return (
    <section className="panel">
      <header className="panel-header">
        <span>Profil de mission</span>
        <span className="text-slate-500 normal-case">{profiles.length} profils</span>
      </header>
      <div className="p-4 space-y-3">
        <select
          disabled={disabled}
          className="w-full bg-ink-900 border border-ink-600 rounded-md px-3 py-2 text-sm font-mono disabled:opacity-50"
          value={params.profile_id}
          onChange={(e) => onChange({ ...params, profile_id: e.target.value })}
        >
          {profiles.map((p) => (
            <option key={p.id} value={p.id}>
              {p.name} · {Math.round(p.duration_s / 60)} min
            </option>
          ))}
        </select>
        {profiles.find((p) => p.id === params.profile_id) && (
          <p className="text-xs text-slate-400 leading-relaxed">
            {profiles.find((p) => p.id === params.profile_id)!.description}
          </p>
        )}
        <div className="grid grid-cols-2 gap-3 pt-1">
          <ParamField
            label="T° ambiante (°C)"
            value={params.ambient_temp_c}
            onChange={(v) => onChange({ ...params, ambient_temp_c: v })}
            disabled={disabled}
          />
          <ParamField
            label="Cadence (Hz)"
            value={params.tick_hz}
            onChange={(v) => onChange({ ...params, tick_hz: v })}
            disabled={disabled}
            min={1}
            max={60}
            step={1}
          />
        </div>
      </div>
    </section>
  );
}

interface PFProps {
  label: string;
  value: number;
  onChange: (v: number) => void;
  disabled?: boolean;
  min?: number;
  max?: number;
  step?: number;
}

export function ParamField({
  label,
  value,
  onChange,
  disabled,
  min,
  max,
  step,
}: PFProps) {
  return (
    <label className="block">
      <div className="metric-sub mb-1">{label}</div>
      <input
        type="number"
        className="w-full bg-ink-900 border border-ink-600 rounded-md px-3 py-1.5 text-sm font-mono disabled:opacity-50"
        value={value}
        min={min}
        max={max}
        step={step ?? "any"}
        disabled={disabled}
        onChange={(e) => onChange(parseFloat(e.target.value) || 0)}
      />
    </label>
  );
}
