import { useEffect, useState } from "react";
import { api } from "../services/api";
import type { SessionInfo } from "../types";

interface Props {
  refreshKey: number;
}

export function HistoryPanel({ refreshKey }: Props) {
  const [items, setItems] = useState<SessionInfo[]>([]);

  useEffect(() => {
    api.history().then(setItems).catch(() => setItems([]));
  }, [refreshKey]);

  return (
    <section className="panel">
      <header className="panel-header">
        <span>Historique local</span>
        <span className="text-slate-500 normal-case">{items.length}</span>
      </header>
      <div className="px-4 py-3 max-h-56 overflow-y-auto">
        {items.length === 0 ? (
          <div className="text-xs text-slate-500 italic">
            Aucune session sauvegardée. Cliquez sur « Sauvegarder » pendant ou
            après une simulation.
          </div>
        ) : (
          <ul className="space-y-1.5 text-xs font-mono">
            {items.map((it) => (
              <li
                key={it.id}
                className="flex items-center justify-between border-b border-ink-700/60 pb-1.5"
              >
                <div>
                  <div className="text-slate-300">{it.profile_id}</div>
                  <div className="text-slate-500 text-[10px]">
                    {new Date(it.created_at).toLocaleString()}
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-slate-300">
                    {it.energy_consumed_kwh.toFixed(2)} kWh
                  </div>
                  <div className="text-slate-500 text-[10px]">
                    {(it.duration_s / 60).toFixed(1)} min
                  </div>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  );
}
