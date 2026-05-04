import type {
  FlightProfileSummary,
  SessionInfo,
  SimulationParams,
  TelemetryFrame,
} from "../types";

const BASE = "";

async function jget<T>(path: string): Promise<T> {
  const r = await fetch(`${BASE}${path}`);
  if (!r.ok) throw new Error(`GET ${path} -> ${r.status}`);
  return r.json();
}

async function jpost<T>(path: string, body?: unknown): Promise<T> {
  const r = await fetch(`${BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!r.ok) throw new Error(`POST ${path} -> ${r.status}`);
  return r.json();
}

export const api = {
  health: () => jget<{ status: string; version: string }>("/health"),
  profiles: () => jget<FlightProfileSummary[]>("/api/profiles"),
  sessions: () => jget<SessionInfo[]>("/api/sessions"),
  createSession: (params: SimulationParams) =>
    jpost<SessionInfo>("/api/sessions", params),
  start: (sid: string) => jpost(`/api/sessions/${sid}/start`),
  pause: (sid: string) => jpost(`/api/sessions/${sid}/pause`),
  resume: (sid: string) => jpost(`/api/sessions/${sid}/resume`),
  stop: (sid: string) => jpost(`/api/sessions/${sid}/stop`),
  reset: (sid: string) => jpost(`/api/sessions/${sid}/reset`),
  persist: (sid: string) => jpost(`/api/sessions/${sid}/persist`),
  history: () => jget<SessionInfo[]>("/api/history"),
  loadHistoryItem: (sid: string) => jget<{
    id: string;
    profile_id: string;
    duration_s: number;
    energy_consumed_kwh: number;
    params: SimulationParams;
    frames: TelemetryFrame[];
  }>(`/api/history/${sid}`),
  exportUrl: (sid: string) => `/api/sessions/${sid}/export`,
};

export const defaultParams: SimulationParams = {
  aircraft: {
    name: "AURA-LE1",
    mass_kg: 1500,
    wing_area_m2: 15,
    cd0: 0.026,
    aspect_ratio: 9,
    oswald: 0.85,
    propeller_efficiency: 0.83,
  },
  battery: {
    capacity_kwh: 80,
    nominal_voltage_v: 400,
    internal_resistance_ohm: 0.05,
    initial_soc: 1,
    initial_temp_c: 20,
    mass_kg: 420,
  },
  motor: {
    max_power_kw: 180,
    base_efficiency: 0.94,
    kv_rpm_per_volt: 8.5,
    initial_temp_c: 20,
  },
  profile_id: "cruise_short",
  ambient_temp_c: 15,
  tick_hz: 10,
};
