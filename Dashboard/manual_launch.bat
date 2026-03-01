@echo off
set ELECTRON_RUN_AS_NODE=
set NODE_ENV=development
echo Environment Cleared. Launching Electron in DEV mode (localhost:5173)...
echo Ensure 'npm run dev' is running in another terminal!
.\frontend\node_modules\.bin\electron .\frontend\main-process\main.js
