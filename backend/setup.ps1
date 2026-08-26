# Run this ONCE from inside the backend/ folder:
#   .\setup.ps1
#
# Creates the virtual environment, installs everything, and copies
# .env.example to .env if you don't have one yet. Safe to re-run.

Write-Host "Creating virtual environment (.venv)..." -ForegroundColor Cyan
python -m venv .venv

Write-Host "Activating it..." -ForegroundColor Cyan
& .\.venv\Scripts\Activate.ps1

Write-Host "Installing requirements..." -ForegroundColor Cyan
pip install -r requirements.txt

if (-not (Test-Path ".env")) {
    Write-Host "Creating .env from .env.example..." -ForegroundColor Cyan
    Copy-Item ".env.example" ".env"
    Write-Host "Now open .env and fill in your API key(s)." -ForegroundColor Yellow
} else {
    Write-Host ".env already exists, leaving it as-is." -ForegroundColor Green
}

Write-Host ""
Write-Host "Done. To install a specific LLM provider's SDK:" -ForegroundColor Green
Write-Host "  pip install google-genai   # for Gemini"
Write-Host "  pip install openai         # for OpenAI"
Write-Host ""
Write-Host "Then run the server with: .\run.ps1" -ForegroundColor Green
