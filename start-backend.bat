@echo off
setlocal
set ROOT=%~dp0
set BACKEND=%ROOT%backend

cd /d "%BACKEND%"

if not exist ".venv" (
    echo [1/3] Creating virtual environment...
    py -m venv .venv
)

echo [2/3] Installing packages...
call .venv\Scripts\activate.bat
pip install -r requirements-local.txt -q

if not exist "uploads" mkdir uploads

echo [3/3] Starting backend at http://localhost:8000
echo Swagger docs: http://localhost:8000/docs
echo.
set PYTHONPATH=%ROOT%
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --env-file "%ROOT%.env"
