@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul

set "PORT=%~1"
if "%PORT%"=="" set "PORT=8003"

if not exist ".env" (
    echo [ERROR] .env file not found in "%~dp0".
    echo Copy .env.example to .env and fill in LLM_BASE_URL, LLM_API_KEY, and LLM_MODEL.
    pause
    exit /b 1
)

set "PYTHON=python"
if exist ".venv\Scripts\python.exe" set "PYTHON=.venv\Scripts\python.exe"
if exist "venv\Scripts\python.exe" set "PYTHON=venv\Scripts\python.exe"

"%PYTHON%" -m uvicorn --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] uvicorn is not installed for "%PYTHON%".
    echo Run: "%PYTHON%" -m pip install -r requirements.txt
    pause
    exit /b 1
)

echo Starting CodeBac Question Generator Service...
echo Base URL:     http://127.0.0.1:%PORT%
echo Swagger Docs: http://127.0.0.1:%PORT%/docs
echo Health Check: http://127.0.0.1:%PORT%/health
echo.

"%PYTHON%" -m uvicorn main:app --host 0.0.0.0 --port %PORT%
if errorlevel 1 (
    echo.
    echo [ERROR] Server exited with an error.
)
pause

