import type { SimulationParams } from "../types";
import { ParamField } from "./MissionPanel";

interface Props {
  params: SimulationParams;
  onChange: (p: SimulationParams) => void;
  disabled: boolean;
}

export function ParametersPanel({ params, onChange, disabled }: Props) {
  return (
    <section className="panel">
      <header className="panel-header">
        <span>Paramètres système</span>
        <span className="text-slate-500 normal-case">{params.aircraft.name}</span>
      </header>
      <div className="p-4 space-y-5">
        <Group title="Avion">
          <div className="grid grid-cols-2 gap-3">
            <ParamField
              label="Masse (kg)"
              value={params.aircraft.mass_kg}
              onChange={(v) =>
                onChange({
                  ...params,
                  aircraft: { ...params.aircraft, mass_kg: v },
                })
              }
              disabled={disabled}
            />
            <ParamField
              label="Surface aile (m²)"
              value={params.aircraft.wing_area_m2}
              onChange={(v) =>
                onChange({
                  ...params,
                  aircraft: { ...params.aircraft, wing_area_m2: v },
                })
              }
              disabled={disabled}
            />
            <ParamField
              label="CD0"
              value={params.aircraft.cd0}
              onChange={(v) =>
                onChange({
                  ...params,
                  aircraft: { ...params.aircraft, cd0: v },
                })
              }
              disabled={disabled}
              step={0.001}
            />
            <ParamField
              label="η hélice"
              value={params.aircraft.propeller_efficiency}
              onChange={(v) =>
                onChange({
                  ...params,
                  aircraft: { ...params.aircraft, propeller_efficiency: v },
                })
              }
              disabled={disabled}
              step={0.01}
            />
          </div>
        </Group>
        <Group title="Batterie">
          <div className="grid grid-cols-2 gap-3">
            <ParamField
              label="Capacité (kWh)"
              value={params.battery.capacity_kwh}
              onChange={(v) =>
                onChange({
                  ...params,
                  battery: { ...params.battery, capacity_kwh: v },
                })
              }
              disabled={disabled}
            />
            <ParamField
              label="Tension nominale (V)"
              value={params.battery.nominal_voltage_v}
              onChange={(v) =>
                onChange({
                  ...params,
                  battery: { ...params.battery, nominal_voltage_v: v },
                })
              }
              disabled={disabled}
            />
            <ParamField
              label="R interne (Ω)"
              value={params.battery.internal_resistance_ohm}
              onChange={(v) =>
                onChange({
                  ...params,
                  battery: {
                    ...params.battery,
                    internal_resistance_ohm: v,
                  },
                })
              }
              disabled={disabled}
              step={0.001}
            />
            <ParamField
              label="SoC initial"
              value={params.battery.initial_soc}
              onChange={(v) =>
                onChange({
                  ...params,
                  battery: { ...params.battery, initial_soc: v },
                })
              }
              disabled={disabled}
              min={0}
              max={1}
              step={0.05}
            />
          </div>
        </Group>
        <Group title="Moteur">
          <div className="grid grid-cols-2 gap-3">
            <ParamField
              label="Puissance max (kW)"
              value={params.motor.max_power_kw}
              onChange={(v) =>
                onChange({
                  ...params,
                  motor: { ...params.motor, max_power_kw: v },
                })
              }
              disabled={disabled}
            />
            <ParamField
              label="Rendement nominal"
              value={params.motor.base_efficiency}
              onChange={(v) =>
                onChange({
                  ...params,
                  motor: { ...params.motor, base_efficiency: v },
                })
              }
              disabled={disabled}
              step={0.01}
            />
          </div>
        </Group>
      </div>
    </section>
  );
}

function Group({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <div>
      <div className="text-[11px] uppercase tracking-widest text-slate-500 mb-2">
        {title}
      </div>
      {children}
    </div>
  );
}
