@echo off
cd /d "%~dp0frontend"

:: 패키지 없으면 설치
if not exist "node_modules" (
    echo [1/2] 패키지 설치 중...
    npm install
)

:: 프론트엔드 실행
echo [2/2] 프론트엔드 시작 (http://localhost:5173)
npm run dev
