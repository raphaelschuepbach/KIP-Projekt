# Game Interface Dashboard starten
Write-Host "Starte Game Interface Dashboard..." -ForegroundColor Cyan
if (Test-Path "..\venv\Scripts\Activate.ps1") {
    & ..\venv\Scripts\Activate.ps1
}
python app.py
