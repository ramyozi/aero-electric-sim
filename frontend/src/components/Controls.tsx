import type { SimulationStatus } from "../types";

interface Props {
  status: SimulationStatus;
  hasSession: boolean;
  onStart: () => void;
  onPause: () => void;
  onResume: () => void;
  onStop: () => void;
  onReset: () => void;
  onPersist: () => void;
  onExport: () => void;
  busy: boolean;
}

export function Controls({
  status,
  hasSession,
  onStart,
  onPause,
  onResume,
  onStop,
  onReset,
  onPersist,
  onExport,
  busy,
}: Props) {
  const isRunning = status === "running";
  const isPaused = status === "paused";

  return (
    <div className="flex flex-wrap items-center gap-2">
      {!hasSession || status === "idle" || status === "finished" ? (
        <button className="btn-primary" disabled={busy} onClick={onStart}>
          ▶ Démarrer
        </button>
      ) : isRunning ? (
        <button className="btn-secondary" onClick={onPause}>
          ⏸ Pause
        </button>
      ) : isPaused ? (
        <button className="btn-primary" onClick={onResume}>
          ▶ Reprendre
        </button>
      ) : null}

      <button
        className="btn-ghost"
        disabled={!hasSession || busy}
        onClick={onStop}
      >
        ⏹ Stop
      </button>
      <button
        className="btn-ghost"
        disabled={!hasSession || busy}
        onClick={onReset}
      >
        ↺ Reset
      </button>
      <span className="mx-2 h-5 w-px bg-ink-600" />
      <button
        className="btn-secondary"
        disabled={!hasSession}
        onClick={onPersist}
      >
        ⤓ Sauvegarder
      </button>
      <button
        className="btn-secondary"
        disabled={!hasSession}
        onClick={onExport}
      >
        ↗ Export JSON
      </button>
    </div>
  );
}
