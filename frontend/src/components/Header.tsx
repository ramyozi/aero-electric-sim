import type { SimulationStatus } from "../types";

const STATUS_LABEL: Record<SimulationStatus, string> = {
  idle: "Inactif",
  running: "En cours",
  paused: "En pause",
  finished: "Terminée",
  error: "Erreur",
};

const STATUS_COLOR: Record<SimulationStatus, string> = {
  idle: "bg-slate-500",
  running: "bg-signal-ok animate-pulse",
  paused: "bg-signal-warn",
  finished: "bg-sky-accent",
  error: "bg-signal-err",
};

interface Props {
  status: SimulationStatus;
  connected: boolean;
  sessionId: string | null;
}

export function Header({ status, connected, sessionId }: Props) {
  return (
    <header className="flex items-center justify-between px-6 py-3 border-b border-ink-700 bg-ink-800/60 backdrop-blur">
      <div className="flex items-center gap-3">
        <div className="w-9 h-9 rounded-lg bg-sky-accent/15 border border-sky-accent/40 flex items-center justify-center">
          <svg
            className="w-5 h-5 text-sky-accent"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1L15 22v-1.5L13 19v-5.5l8 2.5z" />
          </svg>
        </div>
        <div>
          <div className="text-sm font-semibold tracking-wide text-slate-100">
            AERO ELECTRIC SIM
          </div>
          <div className="text-[10px] uppercase tracking-[0.25em] text-slate-500">
            Banc de simulation propulsion électrique
          </div>
        </div>
      </div>

      <div className="flex items-center gap-5">
        <div className="flex items-center text-xs">
          <span className={`dot ${STATUS_COLOR[status]}`}></span>
          <span className="text-slate-300">{STATUS_LABEL[status]}</span>
        </div>
        <div className="flex items-center text-xs">
          <span
            className={`dot ${connected ? "bg-signal-ok" : "bg-slate-500"}`}
          ></span>
          <span className="text-slate-400">
            WS {connected ? "connecté" : "déconnecté"}
          </span>
        </div>
        {sessionId && (
          <div className="font-mono text-xs text-slate-500">
            session #{sessionId}
          </div>
        )}
      </div>
    </header>
  );
}
