# Projektumsetzung - Unihockey Statistics System

Dieser Ordner enthält die vollständige Implementierung des Unihockey Statistics Systems.

## Projektstruktur

```
Projektumsetzung/
├── backend/              # FastAPI Backend
├── dashboard_game_interface/   # Game Interface Dashboard
├── dashboard_liveticker/       # Liveticker Dashboard
├── requirements.txt      # Gemeinsame Dependencies
└── README.md            # Diese Datei
```

## Schnellstart - Einmal Setup, dann nur noch starten!

### ⚡ Schnellste Methode (Empfohlen!)

**1. Einmal Setup ausführen:**
```powershell
.\complete_setup.ps1
```

**2. Dann nur noch starten:**
```powershell
.\start_all.ps1
```

Fertig! Alle Komponenten laufen.

Siehe `README_SETUP.md` für Details.

---

### Option 1: Automatisches Setup (Alternative)

**PowerShell:**
```powershell
.\setup.ps1
```

**CMD:**
```cmd
setup.bat
```

### Option 2: Manuelle Installation

#### 1. Virtuelle Umgebung erstellen

```powershell
# Im Hauptordner Projektumsetzung
python -m venv venv

# Aktivieren (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Aktivieren (Windows CMD)
venv\Scripts\activate.bat
```

**Falls ExecutionPolicy-Fehler (PowerShell):**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### 2. Dependencies installieren

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

**Falls `psycopg2-binary` Probleme macht (Windows):**
- Installiere eine neuere Version: `pip install psycopg2-binary --upgrade`
- Oder verwende SQLite für Entwicklung: Ändere `DATABASE_URL` in `.env` zu SQLite

**Falls `pandas`/`numpy` Installationsfehler (C++ Compiler):**
- **Empfohlen:** Verwende `.\install_windows.ps1` (nutzt nur vorgefertigte Wheels)
- Oder siehe `INSTALL_WINDOWS.md` für weitere Lösungen

### 3. Umgebungsvariablen konfigurieren

Erstelle eine `.env` Datei im `backend/` Ordner:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/unihockey
# Oder für SQLite (Entwicklung):
# DATABASE_URL=sqlite:///./unihockey.db

HOST=0.0.0.0
PORT=8000
```

### 4. Datenbank initialisieren

```powershell
cd backend
python init_players.py
```

## Starten der Anwendung

### Option 1: Alle Komponenten automatisch starten (Empfohlen)

**PowerShell:**
```powershell
.\start_all.ps1
```

Dies startet alle Komponenten in separaten Fenstern.

### Option 2: Manuell starten

#### Backend starten

```powershell
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Game Interface Dashboard starten

In einem neuen Terminal:

```powershell
cd dashboard_game_interface
python app.py
```

Dashboard läuft auf: http://localhost:8501

#### Liveticker Dashboard starten

In einem weiteren Terminal:

```powershell
cd dashboard_liveticker
python app.py
```

Dashboard läuft auf: http://localhost:8502

## Entwicklung mit SQLite (ohne PostgreSQL)

Falls PostgreSQL nicht installiert ist, kann SQLite verwendet werden:

1. Ändere `DATABASE_URL` in `.env`:
   ```env
   DATABASE_URL=sqlite:///./unihockey.db
   ```

2. Installiere SQLAlchemy mit SQLite-Unterstützung (bereits in requirements.txt)

3. Starte das Backend wie gewohnt

## Troubleshooting

### psycopg2-binary Installationsfehler

**Problem:** `pg_config executable not found`

**Lösungen:**
1. Installiere eine neuere Version: `pip install psycopg2-binary --upgrade`
2. Verwende SQLite für Entwicklung (siehe oben)
3. Installiere PostgreSQL-Tools und füge sie zum PATH hinzu

### Port bereits belegt

Wenn Port 8000, 8501 oder 8502 bereits belegt ist:
- Ändere die Ports in den jeweiligen `app.py` Dateien
- Oder beende die anderen Prozesse

## Weitere Informationen

Siehe auch:
- `backend/README.md` - Backend-Dokumentation
- `dashboard_game_interface/README.md` - Game Interface Dashboard
- `dashboard_liveticker/README.md` - Liveticker Dashboard

