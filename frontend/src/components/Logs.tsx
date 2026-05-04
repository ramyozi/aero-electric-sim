import { useEffect, useRef } from "react";
import type { TelemetryFrame } from "../types";

interface Props {
  frames: TelemetryFrame[];
  events: string[];
}

const PHASE_COLOR: Record<string, string> = {
  taxi: "text-slate-400",
  takeoff: "text-yellow-300",
  climb: "text-sky-300",
  cruise: "text-emerald-300",
  descent: "text-amber-300",
  approach: "text-violet-300",
  landing: "text-rose-300",
};

export function Logs({ frames, events }: Props) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    ref.current?.scrollTo({ top: ref.current.scrollHeight });
  }, [frames.length, events.length]);

  // Détection de transitions de phase pour ne logguer que les changements
  const phaseChanges: { t: number; phase: string; line: string }[] = [];
  let prev: string | null = null;
  for (const f of frames) {
    if (f.phase !== prev) {
      phaseChanges.push({
        t: f.t,
        phase: f.phase,
        line: `Transition de phase → ${f.phase.toUpperCase()} (alt ${f.altitude_m.toFixed(0)} m, V ${f.speed_kts.toFixed(0)} kt)`,
      });
      prev = f.phase;
    }
  }

  const merged = [
    ...events.map((e, i) => ({ key: `e${i}`, ts: 0, phase: "taxi", line: e })),
    ...phaseChanges.map((p, i) => ({
      key: `p${i}`,
      ts: p.t,
      phase: p.phase,
      line: p.line,
    })),
  ];

  return (
    <section className="panel flex flex-col h-full">
      <header className="panel-header">
        <span>Logs simulation</span>
        <span className="text-slate-500 normal-case">
          {merged.length} entrée{merged.length > 1 ? "s" : ""}
        </span>
      </header>
      <div
        ref={ref}
        className="flex-1 overflow-y-auto px-4 py-3 font-mono text-xs space-y-1.5"
        style={{ maxHeight: 280 }}
      >
        {merged.length === 0 && (
          <div className="text-slate-500 italic">
            Aucun événement. Lancez la simulation pour voir le journal.
          </div>
        )}
        {merged.map((m) => (
          <div key={m.key} className="flex gap-3">
            <span className="text-slate-500 w-14 shrink-0">
              {m.ts ? `+${m.ts.toFixed(0)}s` : "—"}
            </span>
            <span
              className={`${PHASE_COLOR[m.phase] ?? "text-slate-300"}`}
            >
              {m.line}
            </span>
          </div>
        ))}
      </div>
    </section>
  );
}
