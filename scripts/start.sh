#!/usr/bin/env bash
# Lance backend et frontend (Linux/macOS/WSL/Git Bash).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

(
  cd "$ROOT/backend"
  python -m uvicorn app.main:app --reload --port 8000
) &
BACK_PID=$!

(
  cd "$ROOT/frontend"
  npm run dev
) &
FRONT_PID=$!

trap "kill $BACK_PID $FRONT_PID 2>/dev/null || true" EXIT
wait
