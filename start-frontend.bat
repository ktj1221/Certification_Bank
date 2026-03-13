@echo off
cd /d "%~dp0frontend"

if not exist "node_modules" (
    echo [1/2] Installing packages...
    npm install
)

echo [2/2] Starting frontend at http://localhost:5173
npm run dev
