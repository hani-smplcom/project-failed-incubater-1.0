@echo off
echo Starting Sovereign Incubator Dashboard...

start "Sovereign Backend" cmd /k "cd backend && python server.py"
start "Sovereign Frontend" cmd /k "cd frontend && npm run dev"

echo System Online.
exit
