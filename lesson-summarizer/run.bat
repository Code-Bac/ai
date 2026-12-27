@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul

set "PORT=%~1"
if "%PORT%"=="" set "PORT=8002"

if not exist ".env" (
    echo [ERROR] .env file not found in "%~dp0".
    echo Copy .env.example to .env and set GEMINI_API_KEY=your_key_here
    pause
    exit /b 1
)

set "PYTHON="
if exist ".venv\Scripts\python.exe" set "PYTHON=.venv\Scripts\python.exe"
if not defined PYTHON if exist "venv\Scripts\python.exe" set "PYTHON=venv\Scripts\python.exe"
if not defined PYTHON (
    where python >nul 2>&1
    if not errorlevel 1 set "PYTHON=python"
)

if not defined PYTHON (
    echo [ERROR] Python was not found in PATH or in .venv / venv.
    pause
    exit /b 1
)

"%PYTHON%" -c "import fastapi, uvicorn, google.genai, pypdf, dotenv" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Missing required Python packages for "%PYTHON%".
    echo Run the following command to install them:
    echo   "%PYTHON%" -m pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

echo Starting CodeBac Lesson Summarizer Service...
echo Python:       %PYTHON%
echo Base URL:     http://127.0.0.1:%PORT%
echo Swagger Docs: http://127.0.0.1:%PORT%/docs
echo Health Check: http://127.0.0.1:%PORT%/health
echo Press Ctrl+C to stop.
echo.

"%PYTHON%" -m uvicorn main:app --host 0.0.0.0 --port %PORT%
if errorlevel 1 (
    echo.
    echo [ERROR] Server exited with an error.
)
pause
