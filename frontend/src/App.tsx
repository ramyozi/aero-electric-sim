import { useEffect, useMemo, useState } from "react";
import { Header } from "./components/Header";
import { KPIBar } from "./components/KPIBar";
import { BatteryPanel } from "./components/BatteryPanel";
import { MotorPanel } from "./components/MotorPanel";
import {
  AltitudeChart,
  EnergyChart,
  PowerChart,
  TempChart,
} from "./components/Charts";
import { MissionPanel } from "./components/MissionPanel";
import { ParametersPanel } from "./components/ParametersPanel";
import { Logs } from "./components/Logs";
import { Controls } from "./components/Controls";
import { HistoryPanel } from "./components/HistoryPanel";
import { useTelemetryStream } from "./hooks/useWebSocket";
import { api, defaultParams } from "./services/api";
import type { SessionInfo, SimulationParams, SimulationStatus } from "./types";

export default function App() {
  const [params, setParams] = useState<SimulationParams>(defaultParams);
  const [session, setSession] = useState<SessionInfo | null>(null);
  const [status, setStatus] = useState<SimulationStatus>("idle");
  const [events, setEvents] = useState<string[]>([]);
  const [historyKey, setHistoryKey] = useState(0);
  const [busy, setBusy] = useState(false);

  const { frames, connected } = useTelemetryStream(session?.id ?? null);
  const last = frames[frames.length - 1] ?? null;

  // Surveille la fin de simulation (SoC=0 ou durée atteinte côté backend)
  useEffect(() => {
    if (!session) return;
    const id = setInterval(async () => {
      try {
        const all = await api.sessions();
        const me = all.find((s) => s.id === session.id);
        if (me && me.status !== status) {
          setStatus(me.status);
          if (me.status === "finished") {
            pushEvent("Simulation terminée");
          }
        }
      } catch {
        /* offline */
      }
    }, 1500);
    return () => clearInterval(id);
  }, [session, status]);

  const pushEvent = (line: string) =>
    setEvents((e) => [...e, `[${new Date().toLocaleTimeString()}] ${line}`]);

  const handleStart = async () => {
    setBusy(true);
    try {
      let s = session;
      if (!s || status === "finished") {
        s = await api.createSession(params);
        setSession(s);
        pushEvent(
          `Nouvelle session ${s.id} créée — profil ${params.profile_id}`
        );
      }
      await api.start(s.id);
      setStatus("running");
      pushEvent("Simulation démarrée");
    } finally {
      setBusy(false);
    }
  };

  const handlePause = async () => {
    if (!session) return;
    await api.pause(session.id);
    setStatus("paused");
    pushEvent("Simulation en pause");
  };

  const handleResume = async () => {
    if (!session) return;
    await api.resume(session.id);
    setStatus("running");
    pushEvent("Reprise de la simulation");
  };

  const handleStop = async () => {
    if (!session) return;
    await api.stop(session.id);
    setStatus("finished");
    pushEvent("Simulation arrêtée");
  };

  const handleReset = async () => {
    if (!session) return;
    await api.reset(session.id);
    setStatus("idle");
    setEvents([]);
    pushEvent("Réinitialisation");
  };

  const handlePersist = async () => {
    if (!session) return;
    await api.persist(session.id);
    pushEvent("Session sauvegardée dans l'historique local");
    setHistoryKey((k) => k + 1);
  };

  const handleExport = () => {
    if (!session) return;
    window.open(api.exportUrl(session.id), "_blank");
    pushEvent("Export JSON téléchargé");
  };

  const disabledEdition = useMemo(
    () => status === "running" || status === "paused",
    [status]
  );

  return (
    <div className="min-h-screen flex flex-col">
      <Header
        status={status}
        connected={connected}
        sessionId={session?.id ?? null}
      />

      <main className="flex-1 p-4 lg:p-6 grid grid-cols-12 gap-4">
        <div className="col-span-12 lg:col-span-9 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="text-xs uppercase tracking-widest text-slate-500">
              Telemetry · {frames.length} frames
            </div>
            <Controls
              status={status}
              hasSession={!!session}
              onStart={handleStart}
              onPause={handlePause}
              onResume={handleResume}
              onStop={handleStop}
              onReset={handleReset}
              onPersist={handlePersist}
              onExport={handleExport}
              busy={busy}
            />
          </div>

          <KPIBar frame={last} />

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <BatteryPanel frame={last} />
            <MotorPanel frame={last} />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <PowerChart frames={frames} />
            <EnergyChart frames={frames} />
            <TempChart frames={frames} />
            <AltitudeChart frames={frames} />
          </div>

          <Logs frames={frames} events={events} />
        </div>

        <aside className="col-span-12 lg:col-span-3 space-y-4">
          <MissionPanel
            params={params}
            onChange={setParams}
            disabled={disabledEdition}
          />
          <ParametersPanel
            params={params}
            onChange={setParams}
            disabled={disabledEdition}
          />
          <HistoryPanel refreshKey={historyKey} />
        </aside>
      </main>

      <footer className="px-6 py-3 border-t border-ink-700 text-xs text-slate-500 flex items-center justify-between">
        <span>Aero Electric Sim · Prototype R&D</span>
        <span className="font-mono">
          η_moteur {last ? (last.motor_efficiency * 100).toFixed(1) : "—"}% ·
          P_bus {last ? last.power_delivered_kw.toFixed(1) : "—"} kW
        </span>
      </footer>
    </div>
  );
}
