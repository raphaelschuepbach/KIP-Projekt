# PowerShell Skript zum Starten aller Komponenten

Write-Host "=== Starte Unihockey Statistics System ===" -ForegroundColor Cyan
Write-Host ""

# Prüfe ob venv aktiviert ist
if (-not $env:VIRTUAL_ENV) {
    Write-Host "Aktiviere virtuelle Umgebung..." -ForegroundColor Yellow
    if (Test-Path "venv\Scripts\Activate.ps1") {
        & .\venv\Scripts\Activate.ps1
    } else {
        Write-Host "FEHLER: venv nicht gefunden! Führe zuerst complete_setup.ps1 aus." -ForegroundColor Red
        exit 1
    }
}

# Prüfe ob Backend .env existiert
if (-not (Test-Path "backend\.env")) {
    Write-Host "WARNUNG: backend/.env nicht gefunden!" -ForegroundColor Yellow
    Write-Host "Führe complete_setup.ps1 aus um alles zu konfigurieren." -ForegroundColor Yellow
    Write-Host ""
}

Write-Host "Starte alle Komponenten in separaten PowerShell-Fenstern..." -ForegroundColor Yellow
Write-Host ""

# Starte Backend
Write-Host "1. Starte Backend..." -ForegroundColor Cyan
if (Test-Path "backend\start_backend.ps1") {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\backend'; .\start_backend.ps1"
} else {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\backend'; if (Test-Path '..\venv\Scripts\Activate.ps1') { & ..\venv\Scripts\Activate.ps1 }; python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
}
Start-Sleep -Seconds 3

# Starte Game Interface Dashboard
Write-Host "2. Starte Game Interface Dashboard..." -ForegroundColor Cyan
if (Test-Path "dashboard_game_interface\start_dashboard.ps1") {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\dashboard_game_interface'; .\start_dashboard.ps1"
} else {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\dashboard_game_interface'; if (Test-Path '..\venv\Scripts\Activate.ps1') { & ..\venv\Scripts\Activate.ps1 }; python app.py"
}
Start-Sleep -Seconds 2

# Starte Liveticker Dashboard
Write-Host "3. Starte Liveticker Dashboard..." -ForegroundColor Cyan
if (Test-Path "dashboard_liveticker\start_dashboard.ps1") {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\dashboard_liveticker'; .\start_dashboard.ps1"
} else {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\dashboard_liveticker'; if (Test-Path '..\venv\Scripts\Activate.ps1') { & ..\venv\Scripts\Activate.ps1 }; python app.py"
}
Start-Sleep -Seconds 2

Write-Host ""
Write-Host "=== Alle Komponenten gestartet ===" -ForegroundColor Green
Write-Host ""
Write-Host "URLs:" -ForegroundColor Cyan
Write-Host "  Backend API:     http://localhost:8000" -ForegroundColor Yellow
Write-Host "  API Docs:        http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "  Game Interface:  http://localhost:8501" -ForegroundColor Yellow
Write-Host "  Liveticker:      http://localhost:8502" -ForegroundColor Yellow
Write-Host ""
Write-Host "Drücke eine beliebige Taste zum Beenden dieses Skripts." -ForegroundColor Gray
Write-Host "(Die anderen Fenster bleiben geöffnet)" -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
