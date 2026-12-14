@echo off
setlocal
cd /d "%~dp0backend" || exit /b 1
set "DATABASE_URL=sqlite:///./bondhu.db"
set "LLM_PROVIDER=none"
if /I "%~1"=="ollama" set "LLM_PROVIDER=ollama"
set "GEMINI_API_KEY="
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
    python -m venv .venv || goto failed
    "%PY%" -m pip install -r requirements.txt || goto failed
)
if not exist "bondhu.db" (
    "%PY%" -m app.seed || goto failed
)
echo Keep this window open. Ctrl+C stops Bondhu.
"%PY%" launch_browser.py "%~1" || goto failed
exit /b 0
:failed
echo Bondhu could not start. Check the error above.
pause
exit /b 1
