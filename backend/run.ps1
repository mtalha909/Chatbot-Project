# Run this every time you want to start the backend:
#   .\run.ps1
#
# This always activates .venv first, so you can't accidentally run
# uvicorn from your global Python install (the cause of the
# "ModuleNotFoundError: No module named 'google'" style errors).

if (-not (Test-Path ".\.venv\Scripts\Activate.ps1")) {
    Write-Host "No .venv found. Run .\setup.ps1 first." -ForegroundColor Red
    exit 1
}

& .\.venv\Scripts\Activate.ps1
Write-Host "Virtual environment active. Starting server on http://localhost:8000 ..." -ForegroundColor Green
uvicorn app.main:app --reload --port 8000
