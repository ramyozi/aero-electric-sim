@echo off
REM Lance backend et frontend dans deux fenetres separees (Windows).

setlocal
set "ROOT=%~dp0.."
pushd "%ROOT%"

start "aero-backend" cmd /k "cd backend && python -m uvicorn app.main:app --reload --port 8000"
start "aero-frontend" cmd /k "cd frontend && npm run dev"

popd
endlocal
