@echo off
setlocal
set ROOT=%~dp0
set BACKEND=%ROOT%backend

cd /d "%BACKEND%"

:: 가상환경 없으면 생성
if not exist ".venv" (
    echo [1/3] 가상환경 생성 중...
    py -m venv .venv
)

:: 패키지 설치
echo [2/3] 패키지 설치 중...
call .venv\Scripts\activate.bat
pip install -r requirements-local.txt -q

:: 업로드 폴더 생성
if not exist "uploads" mkdir uploads

:: 백엔드 실행 (PYTHONPATH를 루트로 설정 → celery_worker 모듈 인식)
echo [3/3] 백엔드 시작 (http://localhost:8000)
echo API 문서: http://localhost:8000/docs
echo.
set PYTHONPATH=%ROOT%
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
