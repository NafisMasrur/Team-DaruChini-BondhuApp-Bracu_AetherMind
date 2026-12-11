# Start Bondhu locally (backend + frontend) at http://127.0.0.1:8000
# First run sets up Python packages and the SQLite database. No AI key is used.
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "backend")
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
}
$env:DATABASE_URL = "sqlite:///./bondhu.db"
$env:LLM_PROVIDER = "none"
$env:GEMINI_API_KEY = ""
if (-not (Test-Path "bondhu.db")) { .\.venv\Scripts\python.exe -m app.seed }
Write-Host "Bondhu: http://127.0.0.1:8000   (API docs: http://127.0.0.1:8000/docs)   Stop: Ctrl+C"
.\.venv\Scripts\python.exe run_local.py
