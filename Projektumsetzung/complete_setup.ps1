# PowerShell Skript für vollständige Installation und Konfiguration
# Installiert alles automatisch - danach nur noch starten nötig

Write-Host "=== Vollständige Installation - Unihockey Statistics System ===" -ForegroundColor Cyan
Write-Host ""

# Schritt 1: Prüfe Python
Write-Host "1. Prüfe Python-Installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version
    Write-Host "   Gefunden: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "   FEHLER: Python ist nicht installiert!" -ForegroundColor Red
    Write-Host "   Installiere Python 3.8+ von https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}

# Schritt 2: Erstelle virtuelle Umgebung
Write-Host ""
Write-Host "2. Erstelle virtuelle Umgebung..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "   Warnung: venv existiert bereits. Überspringe Erstellung." -ForegroundColor Yellow
} else {
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "   FEHLER: Virtuelle Umgebung konnte nicht erstellt werden!" -ForegroundColor Red
        exit 1
    }
    Write-Host "   Virtuelle Umgebung erstellt." -ForegroundColor Green
}

# Schritt 3: Aktiviere virtuelle Umgebung
Write-Host ""
Write-Host "3. Aktiviere virtuelle Umgebung..." -ForegroundColor Yellow
if (Test-Path "venv\Scripts\Activate.ps1") {
    & .\venv\Scripts\Activate.ps1
    Write-Host "   Virtuelle Umgebung aktiviert." -ForegroundColor Green
} else {
    Write-Host "   FEHLER: Activate.ps1 nicht gefunden!" -ForegroundColor Red
    exit 1
}

# Schritt 4: Upgrade pip, setuptools, wheel
Write-Host ""
Write-Host "4. Upgrade pip, setuptools, wheel..." -ForegroundColor Yellow
python -m pip install --upgrade pip setuptools wheel --quiet
Write-Host "   Aktualisiert." -ForegroundColor Green

# Schritt 5: Installiere Dependencies (nur Wheels für Windows)
Write-Host ""
Write-Host "5. Installiere Dependencies (nur vorgefertigte Wheels)..." -ForegroundColor Yellow
Write-Host "   Dies kann einige Minuten dauern..." -ForegroundColor Gray

# Installiere numpy und pandas separat (mit --only-binary)
Write-Host "   Installiere numpy..." -ForegroundColor Gray
pip install --only-binary :all: numpy==1.26.4 --quiet 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "   Versuche alternative numpy-Version..." -ForegroundColor Yellow
    pip install numpy==1.24.0 --quiet 2>&1 | Out-Null
}

Write-Host "   Installiere pandas..." -ForegroundColor Gray
pip install --only-binary :all: pandas==2.1.4 --quiet 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "   Versuche alternative pandas-Version..." -ForegroundColor Yellow
    pip install pandas==2.0.0 --quiet 2>&1 | Out-Null
}

# Installiere Rest der Dependencies
Write-Host "   Installiere restliche Dependencies..." -ForegroundColor Gray
$requirementsContent = Get-Content requirements.txt | Where-Object { 
    $_ -notmatch "^numpy" -and $_ -notmatch "^pandas" -and $_ -notmatch "^#.*numpy" -and $_ -notmatch "^#.*pandas" -and $_ -notmatch "^$"
}
$tempFile = "requirements_temp.txt"
$requirementsContent | Out-File -FilePath $tempFile -Encoding utf8
pip install -r $tempFile --quiet
Remove-Item $tempFile -ErrorAction SilentlyContinue

Write-Host "   Dependencies installiert." -ForegroundColor Green

# Schritt 6: Erstelle Backend .env Datei
Write-Host ""
Write-Host "6. Konfiguriere Backend..." -ForegroundColor Yellow

$backendEnvPath = "backend\.env"
if (-not (Test-Path $backendEnvPath)) {
    Write-Host "   Erstelle backend/.env Datei..." -ForegroundColor Gray
    
    # SQLite für einfache Entwicklung
    $envContent = @"
# Datenbank (SQLite für Entwicklung - kein PostgreSQL nötig)
DATABASE_URL=sqlite:///./unihockey.db

# Server-Konfiguration
HOST=0.0.0.0
PORT=8000
"@
    
    # Erstelle backend Ordner falls nicht existiert
    if (-not (Test-Path "backend")) {
        Write-Host "   FEHLER: backend/ Ordner nicht gefunden!" -ForegroundColor Red
        Write-Host "   Bitte verschiebe backend/ nach Projektumsetzung/" -ForegroundColor Yellow
        exit 1
    }
    
    $envContent | Out-File -FilePath $backendEnvPath -Encoding utf8
    Write-Host "   .env Datei erstellt (SQLite)." -ForegroundColor Green
} else {
    Write-Host "   .env Datei existiert bereits." -ForegroundColor Gray
}

# Schritt 7: Initialisiere Datenbank und Spieler
Write-Host ""
Write-Host "7. Initialisiere Datenbank und Spieler..." -ForegroundColor Yellow

if (Test-Path "backend\init_players.py") {
    # Prüfe ob Datenbank bereits existiert
    if (Test-Path "backend\unihockey.db") {
        Write-Host "   Datenbank existiert bereits. Überspringe Initialisierung." -ForegroundColor Gray
    } else {
        Write-Host "   Führe init_players.py aus..." -ForegroundColor Gray
        Set-Location backend
        python init_players.py
        Set-Location ..
        if ($LASTEXITCODE -eq 0) {
            Write-Host "   Spieler initialisiert." -ForegroundColor Green
        } else {
            Write-Host "   Warnung: init_players.py hatte Fehler (möglicherweise bereits initialisiert)." -ForegroundColor Yellow
        }
    }
} else {
    Write-Host "   Warnung: init_players.py nicht gefunden." -ForegroundColor Yellow
}

# Schritt 8: Erstelle Start-Skripte
Write-Host ""
Write-Host "8. Erstelle Start-Skripte..." -ForegroundColor Yellow

# Start-Backend.ps1
$startBackendScript = @"
# Backend starten
Write-Host "Starte Backend..." -ForegroundColor Cyan
if (Test-Path "..\venv\Scripts\Activate.ps1") {
    & ..\venv\Scripts\Activate.ps1
}
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"@
$startBackendScript | Out-File -FilePath "backend\start_backend.ps1" -Encoding utf8

# Start-GameInterface.ps1
$startGameInterfaceScript = @"
# Game Interface Dashboard starten
Write-Host "Starte Game Interface Dashboard..." -ForegroundColor Cyan
if (Test-Path "..\venv\Scripts\Activate.ps1") {
    & ..\venv\Scripts\Activate.ps1
}
python app.py
"@
$startGameInterfaceScript | Out-File -FilePath "dashboard_game_interface\start_dashboard.ps1" -Encoding utf8

# Start-Liveticker.ps1
$startLivetickerScript = @"
# Liveticker Dashboard starten
Write-Host "Starte Liveticker Dashboard..." -ForegroundColor Cyan
if (Test-Path "..\venv\Scripts\Activate.ps1") {
    & ..\venv\Scripts\Activate.ps1
}
python app.py
"@
$startLivetickerScript | Out-File -FilePath "dashboard_liveticker\start_dashboard.ps1" -Encoding utf8

Write-Host "   Start-Skripte erstellt." -ForegroundColor Green

# Schritt 9: Zusammenfassung
Write-Host ""
Write-Host "=== Installation abgeschlossen! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Alles ist vorbereitet. Du kannst jetzt starten:" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend starten:" -ForegroundColor Yellow
Write-Host "  cd backend" -ForegroundColor White
Write-Host "  .\start_backend.ps1" -ForegroundColor White
Write-Host "  Oder: python -m uvicorn app.main:app --reload" -ForegroundColor Gray
Write-Host ""
Write-Host "Game Interface Dashboard starten (in neuem Terminal):" -ForegroundColor Yellow
Write-Host "  cd dashboard_game_interface" -ForegroundColor White
Write-Host "  .\start_dashboard.ps1" -ForegroundColor White
Write-Host "  Oder: python app.py" -ForegroundColor Gray
Write-Host ""
Write-Host "Liveticker Dashboard starten (in neuem Terminal):" -ForegroundColor Yellow
Write-Host "  cd dashboard_liveticker" -ForegroundColor White
Write-Host "  .\start_dashboard.ps1" -ForegroundColor White
Write-Host "  Oder: python app.py" -ForegroundColor Gray
Write-Host ""
Write-Host "Oder verwende start_all.ps1 um alles automatisch zu starten:" -ForegroundColor Cyan
Write-Host "  .\start_all.ps1" -ForegroundColor White
Write-Host ""
Write-Host "URLs:" -ForegroundColor Cyan
Write-Host "  Backend API:     http://localhost:8000" -ForegroundColor White
Write-Host "  API Docs:       http://localhost:8000/docs" -ForegroundColor White
Write-Host "  Game Interface: http://localhost:8501" -ForegroundColor White
Write-Host "  Liveticker:      http://localhost:8502" -ForegroundColor White
Write-Host ""

