export type FlightPhase =
  | "taxi"
  | "takeoff"
  | "climb"
  | "cruise"
  | "descent"
  | "approach"
  | "landing";

export type SimulationStatus =
  | "idle"
  | "running"
  | "paused"
  | "finished"
  | "error";

export interface TelemetryFrame {
  t: number;
  phase: FlightPhase;
  altitude_m: number;
  speed_kts: number;
  throttle: number;
  power_required_kw: number;
  power_delivered_kw: number;
  motor_torque_nm: number;
  motor_rpm: number;
  motor_efficiency: number;
  motor_temp_c: number;
  battery_soc: number;
  battery_voltage_v: number;
  battery_current_a: number;
  battery_temp_c: number;
  energy_consumed_kwh: number;
  range_remaining_km: number;
  endurance_remaining_min: number;
}

export interface BatteryParams {
  capacity_kwh: number;
  nominal_voltage_v: number;
  internal_resistance_ohm: number;
  initial_soc: number;
  initial_temp_c: number;
  mass_kg: number;
}

export interface MotorParams {
  max_power_kw: number;
  base_efficiency: number;
  kv_rpm_per_volt: number;
  initial_temp_c: number;
}

export interface AircraftParams {
  name: string;
  mass_kg: number;
  wing_area_m2: number;
  cd0: number;
  aspect_ratio: number;
  oswald: number;
  propeller_efficiency: number;
}

export interface SimulationParams {
  aircraft: AircraftParams;
  battery: BatteryParams;
  motor: MotorParams;
  profile_id: string;
  ambient_temp_c: number;
  tick_hz: number;
}

export interface FlightProfileSummary {
  id: string;
  name: string;
  description: string;
  duration_s: number;
}

export interface SessionInfo {
  id: string;
  created_at: string;
  profile_id: string;
  status: SimulationStatus;
  duration_s: number;
  energy_consumed_kwh: number;
}
