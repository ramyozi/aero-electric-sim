# Frontend

Dashboard React + Vite + Tailwind + Recharts.

## Lancement

```bash
npm install
npm run dev          # serveur de dev (5173)
npm run build        # build de production
npm run preview      # preview build
```

Le serveur dev proxifie automatiquement `/api` et `/ws` vers
`http://127.0.0.1:8000` (cf. `vite.config.ts`).

## Composants principaux

| Fichier | Rôle |
|---|---|
| `src/App.tsx` | Composition générale |
| `src/components/Header.tsx` | Statut session + WS |
| `src/components/KPIBar.tsx` | KPI principaux (phase, T, alt, V…) |
| `src/components/BatteryPanel.tsx` | État batterie |
| `src/components/MotorPanel.tsx` | État moteur |
| `src/components/Charts.tsx` | Graphiques temps réel (Recharts) |
| `src/components/MissionPanel.tsx` | Sélection profil |
| `src/components/ParametersPanel.tsx` | Édition paramètres |
| `src/components/Logs.tsx` | Journal d'événements |
| `src/components/HistoryPanel.tsx` | Historique local |
| `src/components/Controls.tsx` | Boutons start/pause/stop/reset |
| `src/hooks/useWebSocket.ts` | Souscription WS + buffer frames |
| `src/services/api.ts` | Client REST + paramètres par défaut |
