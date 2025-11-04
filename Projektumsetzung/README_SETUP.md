# Komplettes Setup - Einmal ausführen, dann nur noch starten!

## Schnellste Methode

**Einmal ausführen:**
```powershell
cd KIP-Projekt\Projektumsetzung
.\complete_setup.ps1
```

**Dann nur noch starten:**
```powershell
.\start_all.ps1
```

Fertig! 🎉

## Was macht `complete_setup.ps1`?

1. ✅ Prüft Python-Installation
2. ✅ Erstellt virtuelle Umgebung (`venv`)
3. ✅ Installiert alle Dependencies (inkl. pandas/numpy - nur Wheels)
4. ✅ Konfiguriert Backend (erstellt `.env` mit SQLite)
5. ✅ Initialisiert Datenbank und Spieler
6. ✅ Erstellt Start-Skripte für einfaches Starten

## Nach dem Setup

Du hast jetzt zwei Optionen zum Starten:

### Option 1: Alles automatisch starten
```powershell
.\start_all.ps1
```

Startet alle 3 Komponenten in separaten Fenstern:
- Backend (Port 8000)
- Game Interface Dashboard (Port 8501)
- Liveticker Dashboard (Port 8502)

### Option 2: Manuell einzeln starten

**Terminal 1 - Backend:**
```powershell
cd backend
.\start_backend.ps1
```

**Terminal 2 - Game Interface:**
```powershell
cd dashboard_game_interface
.\start_dashboard.ps1
```

**Terminal 3 - Liveticker:**
```powershell
cd dashboard_liveticker
.\start_dashboard.ps1
```

## URLs

Nach dem Starten sind alle Komponenten verfügbar:
- **Backend API:** http://localhost:8000
- **API Dokumentation:** http://localhost:8000/docs
- **Game Interface Dashboard:** http://localhost:8501
- **Liveticker Dashboard:** http://localhost:8502

## Wichtige Hinweise

### Bei Problemen mit pandas/numpy

Falls `complete_setup.ps1` Probleme beim Installieren von pandas/numpy hat:
```powershell
.\install_windows.ps1
```

### Backend konfigurieren (optional)

Die `.env` Datei wird automatisch mit SQLite erstellt. Für PostgreSQL:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/unihockey
```

### Erneutes Setup

Falls du alles neu installieren möchtest:
1. Lösche `venv/` Ordner
2. Lösche `backend/unihockey.db` (falls SQLite)
3. Führe `complete_setup.ps1` erneut aus

## Troubleshooting

### "Python nicht gefunden"
→ Installiere Python 3.8+ von https://www.python.org/downloads/

### "venv konnte nicht erstellt werden"
→ Stelle sicher, dass Python im PATH ist

### "Dependencies Installation fehlgeschlagen"
→ Führe `.\install_windows.ps1` aus (nutzt nur Wheels)

### "Port bereits belegt"
→ Ändere Ports in den jeweiligen `app.py` Dateien

## Zusammenfassung

**Erste Installation:**
```powershell
.\complete_setup.ps1
```

**Jedes Mal starten:**
```powershell
.\start_all.ps1
```

Das war's! 🚀

