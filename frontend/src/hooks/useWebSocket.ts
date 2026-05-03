import { useEffect, useRef, useState } from "react";
import type { TelemetryFrame } from "../types";

const MAX_FRAMES = 4000;

export function useTelemetryStream(sessionId: string | null) {
  const [frames, setFrames] = useState<TelemetryFrame[]>([]);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!sessionId) return;
    setFrames([]);

    const proto = window.location.protocol === "https:" ? "wss" : "ws";
    const ws = new WebSocket(`${proto}://${window.location.host}/ws/sessions/${sessionId}`);
    wsRef.current = ws;

    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);
    ws.onerror = () => setConnected(false);
    ws.onmessage = (ev) => {
      try {
        const f: TelemetryFrame = JSON.parse(ev.data);
        setFrames((prev) => {
          const next = [...prev, f];
          if (next.length > MAX_FRAMES) next.splice(0, next.length - MAX_FRAMES);
          return next;
        });
      } catch (e) {
        // ignore
      }
    };

    return () => {
      ws.close();
      wsRef.current = null;
    };
  }, [sessionId]);

  return { frames, connected, clear: () => setFrames([]) };
}
