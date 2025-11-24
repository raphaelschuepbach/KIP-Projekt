# Unihockey Statistik-System

Vollständiges Unihockey-Statistik-System mit zwei Dashboards, FastAPI-Backend und Machine-Learning-Vorhersagen.

## 📋 Projekt-Übersicht

Dieses Projekt ist ein umfassendes Statistik- und Analyse-System für Unihockey-Spiele. Es besteht aus drei Hauptkomponenten:

1. **Backend (FastAPI)** - REST-API und WebSocket für Datenverwaltung
   - REST API für CRUD-Operationen (Spieler, Spiele, Events)
   - WebSocket-Server für Echtzeit-Updates
   - SQLite-Datenbank mit SQLAlchemy ORM
   - Automatische Statistiken-Berechnung

2. **Dashboard 1: Spiel-Interface** - Datenerfassung während des Spiels
   - Multi-Page-Dashboard mit Dash
   - Event-Erstellung (Tore, Assists, Strafen, etc.)
   - Timer mit Phasen-Management
   - Offline-Modus mit lokaler DB und Synchronisation

3. **Dashboard 2: Liveticker** - Live-Anzeige, Statistiken, KI-Vorhersagen und Spielberichte
   - Live-Event-Timeline
   - Detaillierte Statistiken mit Charts
   - 4 ML-Modelle für Vorhersagen
   - PDF-Spielberichte mit optionaler ChatGPT-Integration

### Hauptfunktionen

- ✅ **Spiel-Datenerfassung**: Vollständige Erfassung aller Spiel-Events (Tore, Assists, Strafen, etc.)
- ✅ **Live-Updates**: WebSocket-basierte Echtzeit-Updates zwischen Dashboards
- ✅ **Statistiken**: Automatische Berechnung von Spieler- und Team-Statistiken
- ✅ **KI-Vorhersagen**: Machine-Learning-Modelle für Siegwahrscheinlichkeit, nächste Events und Linien-Performance
- ✅ **Spielberichte**: Automatische Generierung von Spielzusammenfassungen (mit optionaler ChatGPT-Integration)
- ✅ **PDF-Export**: Download von Spielberichten als PDF

## 🚀 Schnellstart

### Voraussetzungen

- Python 3.8 oder höher
- Windows 10/11 (für PowerShell-Skripte)
- Internet-Verbindung (für ChatGPT-Integration, optional)

### Installation

1. **Repository klonen oder entpacken**

2. **Virtuelle Umgebung aktivieren**

   Das Projekt verwendet bereits eine virtuelle Umgebung im `Projektumsetzung/venv` Ordner.

   ```powershell
   cd Projektumsetzung
   .\venv\Scripts\Activate.ps1
   ```

3. **Abhängigkeiten installieren** (falls noch nicht installiert)

   ```powershell
   pip install -r requirements.txt
   ```
   
   **Hinweis**: Falls es Probleme mit der Installation gibt (besonders bei numpy/pandas), verwenden Sie stattdessen:
   ```powershell
   pip install -r requirements_windows.txt
   ```

### Starten des gesamten Projekts

**Ein Befehl startet alles:**

```powershell
cd Projektumsetzung
python start.py
```

Dies startet automatisch:
- Backend auf `http://localhost:8000`
- Spiel-Interface-Dashboard auf `http://localhost:8501`
- Liveticker-Dashboard auf `http://localhost:8502`

**Alternative: Manuelles Starten**

Falls Sie die Komponenten einzeln starten möchten:

```powershell
# Terminal 1: Backend
cd backend
..\venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Spiel-Interface
cd dashboard_game_interface
..\venv\Scripts\Activate.ps1
python app.py

# Terminal 3: Liveticker
cd dashboard_liveticker
..\venv\Scripts\Activate.ps1
python app.py
```

## 📁 Projektstruktur

```
KIP-Projekt/
├── Projektumsetzung/              # Haupt-Implementierung
│   ├── backend/                   # FastAPI Backend
│   │   ├── app/
│   │   │   ├── main.py            # FastAPI-App
│   │   │   ├── models/            # SQLAlchemy-Models
│   │   │   ├── schemas/           # Pydantic-Schemas
│   │   │   ├── crud/              # CRUD-Operationen
│   │   │   ├── api/routes/        # API-Routes
│   │   │   └── websocket/         # WebSocket-Manager
│   │   ├── unihockey.db           # SQLite-Datenbank
│   │   └── start_backend.ps1     # Backend-Start-Skript
│   │
│   ├── dashboard_game_interface/  # Spiel-Interface-Dashboard
│   │   ├── app.py                 # Haupt-Dash-App
│   │   ├── layout/                 # Layout-Komponenten
│   │   ├── callbacks/             # Dash-Callbacks
│   │   ├── services/              # Services (API, WebSocket, etc.)
│   │   └── start_dashboard.ps1   # Dashboard-Start-Skript
│   │
│   ├── dashboard_liveticker/      # Liveticker-Dashboard
│   │   ├── app.py                 # Haupt-Dash-App
│   │   ├── layout/                # Layout-Komponenten
│   │   ├── callbacks/             # Dash-Callbacks
│   │   ├── services/              # Services (API, ChatGPT, PDF)
│   │   ├── ml/                    # Machine-Learning-Module
│   │   │   ├── prediction_model.py    # Haupt-ML-Modell
│   │   │   ├── feature_engineering.py # Feature-Extraktion
│   │   │   ├── reset_all.py            # ML-Modelle zurücksetzen
│   │   │   ├── reset_and_retrain.py    # ML-Modelle neu trainieren
│   │   │   └── MODELL_ANALYSE.md      # Modell-Dokumentation
│   │   ├── scripts/               # Zusätzliche Scripts
│   │   └── start_dashboard.ps1   # Dashboard-Start-Skript
│   │
│   ├── venv/                      # Virtuelle Python-Umgebung
│   ├── requirements.txt           # Python-Abhängigkeiten
│   ├── start.py                   # 🚀 EIN-BEFEHL-START-SKRIPT
│   └── TECHNISCHE_DOKUMENTATION.md # 📚 Detaillierte technische Dokumentation
│
├── Blueprint_alt/                 # Alte Blueprint-Versionen
├── Blueprint_neu/                 # Neue Blueprint-Versionen
├── Chats/                         # Chat-Historie
└── README.md                      # Diese Datei
```

## 🎮 Verwendung

### 1. Spiel erstellen

1. Öffnen Sie das **Spiel-Interface-Dashboard** (`http://localhost:8501`)
2. Klicken Sie auf "Spiel erstellen"
3. Wählen Sie:
   - Gegner-Name
   - Spiel-Datum
   - Spieler für Linie 1, 2, 3
   - Torhüter
4. Klicken Sie auf "Spiel starten"

### 2. Events während des Spiels erfassen

Im **Spiel-Interface-Dashboard**:

- **Timer**: Start/Stop/Pause für die Spielzeit
- **Tore**: Klicken Sie auf Spieler-Buttons für Tore
- **Assists**: Klicken Sie auf "Assist" nach einem Tor
- **Strafen**: Klicken Sie auf "Strafe" für einen Spieler
- **Plus/Minus**: Automatisch bei Toren
- **Rückgängig**: Letztes Event löschen

### 3. Live-Ansicht und Statistiken

Im **Liveticker-Dashboard** (`http://localhost:8502`):

- **Liveticker**: Live-Event-Timeline
- **Statistiken**: Detaillierte Spieler- und Team-Statistiken
- **KI-Vorhersagen**: Siegwahrscheinlichkeit, nächste Events, Linien-Performance
- **Spielbericht**: Automatisch generierte Zusammenfassung nach Spielende

### 4. Spiel beenden

Im **Spiel-Interface-Dashboard**:

1. Klicken Sie auf "Spiel beenden"
2. Die Zusammenfassung wird automatisch generiert und gespeichert
3. Im **Liveticker-Dashboard** können Sie den Spielbericht ansehen und als PDF herunterladen

## 🤖 Machine Learning

Das System verwendet **4 ML-Modelle**:

1. **Hauptmodell (Siegwahrscheinlichkeit)**: `SGDClassifier` mit Online Learning
   - Vorhersage der Siegwahrscheinlichkeit basierend auf aktuellen Spiel-Daten
   - 15 Features (Score-Diff, Zeit, Tore, Assists, Momentum, etc.)
   - Lernt kontinuierlich aus neuen Spielen

2. **Event-Modell**: `RandomForestClassifier` für Event-Typ-Vorhersage
   - Vorhersage des nächsten Events (Tor, Strafe)
   - 6 Features (Score-Diff, Zeit, Momentum, etc.)

3. **Event-Spieler-Modell**: `RandomForestClassifier` für Spieler-Vorhersage
   - Vorhersage, welcher Spieler das nächste Event verursacht
   - Verwendet gleiche Features wie Event-Modell

4. **Linien-Performance-Modell**: `RandomForestRegressor` für Plus/Minus-Vorhersage
   - Vorhersage der Plus/Minus-Performance pro Linie am Spielanfang
   - 9 Features (inkl. Spieler- und historische Linien-Performance)
   - Wird nur in den ersten 5 Minuten verwendet

**Wichtig**: Vorhersagen werden erst ab dem **3. beendeten Spiel** angezeigt.

Siehe `Projektumsetzung/dashboard_liveticker/ml/MODELL_ANALYSE.md` für detaillierte Informationen.

## 📊 API-Dokumentation

Nach dem Starten des Backends:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **Health Check**: `http://localhost:8000/health`

## ⚙️ Konfiguration

### ChatGPT-Integration (optional)

Für variierende Spielzusammenfassungen:

1. Erstellen Sie eine `.env` Datei im `dashboard_liveticker` Ordner:
   ```env
   OPENAI_API_KEY=ihr-api-key-hier
   OPENAI_MODEL=gpt-3.5-turbo
   ```

2. Ohne API-Key wird eine Standard-Zusammenfassung generiert.

### Backend-Konfiguration

Standardmäßig verwendet das Backend SQLite (`unihockey.db`). Für PostgreSQL:

1. Erstellen Sie eine `.env` Datei im `backend` Ordner:
   ```env
   DATABASE_URL=postgresql://user:password@localhost/unihockey
   ```

### Dashboard-Konfiguration

Die Dashboards konfigurieren sich automatisch. Bei Bedarf können Sie `.env` Dateien erstellen:

**dashboard_game_interface/.env**:
```env
BACKEND_URL=http://localhost:8000
WS_URL=ws://localhost:8000
```

**dashboard_liveticker/.env**:
```env
BACKEND_URL=http://localhost:8000
WS_URL=ws://localhost:8000
ML_MODEL_PATH=./ml/model.pkl
```

## 🔧 Wartung und Verwaltung

### ML-Modelle zurücksetzen

```powershell
cd Projektumsetzung\dashboard_liveticker\ml
python reset_all.py
```

Dies löscht alle Spiele und Modell-Dateien und startet von vorne.

### ML-Modelle neu trainieren

```powershell
cd Projektumsetzung\dashboard_liveticker\ml
python reset_and_retrain.py
```

Dies trainiert die Modelle neu mit allen vorhandenen Spielen.

### Spieler hinzufügen

```powershell
cd Projektumsetzung\backend
python add_player.py "Spieler Name" FIELD_PLAYER
# oder
python add_player.py "Torhüter Name" GOALKEEPER
```

## 📚 Dokumentation

### Hauptdokumentation
- **[Technische Dokumentation](Projektumsetzung/TECHNISCHE_DOKUMENTATION.md)**: Detaillierte Beschreibung aller Komponenten

### Backend
- **[Backend README](Projektumsetzung/backend/README.md)**: Backend-spezifische Dokumentation
- **[Backend Analyse](Projektumsetzung/backend/BACKEND_ANALYSE.md)**: Detaillierte Analyse des FastAPI-Backends

### Spiel-Interface Dashboard
- **[Spiel-Interface README](Projektumsetzung/dashboard_game_interface/README.md)**: Dashboard-Dokumentation
- **[Dashboard Analyse](Projektumsetzung/dashboard_game_interface/DASHBOARD_ANALYSE.md)**: Detaillierte Analyse des Dashboards
- **[API Client Analyse](Projektumsetzung/dashboard_game_interface/API_CLIENT_ANALYSE.md)**: REST API Kommunikation
- **[WebSocket Client Analyse](Projektumsetzung/dashboard_game_interface/WEBSOCKET_CLIENT_ANALYSE.md)**: Echtzeit-Updates
- **[Local DB Analyse](Projektumsetzung/dashboard_game_interface/LOCAL_DB_ANALYSE.md)**: Offline-Modus Datenbank
- **[Sync Manager Analyse](Projektumsetzung/dashboard_game_interface/SYNC_MANAGER_ANALYSE.md)**: Offline-Synchronisation

### Liveticker Dashboard
- **[Liveticker README](Projektumsetzung/dashboard_liveticker/README.md)**: Liveticker-Dokumentation
- **[Dashboard Analyse](Projektumsetzung/dashboard_liveticker/DASHBOARD_ANALYSE.md)**: Detaillierte Analyse des Dashboards
- **[ChatGPT Generator Analyse](Projektumsetzung/dashboard_liveticker/CHATGPT_GENERATOR_ANALYSE.md)**: Narrative Zusammenfassungen
- **[PDF Generator Analyse](Projektumsetzung/dashboard_liveticker/PDF_GENERATOR_ANALYSE.md)**: PDF-Spielberichte
- **[ML-Modell Analyse](Projektumsetzung/dashboard_liveticker/ml/MODELL_ANALYSE.md)**: Detaillierte Modell-Dokumentation

## 🐛 Fehlerbehebung

### Backend startet nicht

- Prüfen Sie, ob Port 8000 frei ist
- Aktivieren Sie die virtuelle Umgebung: `.\venv\Scripts\Activate.ps1`
- Installieren Sie Abhängigkeiten: `pip install -r requirements.txt`

### Dashboards starten nicht

- Prüfen Sie, ob das Backend läuft (`http://localhost:8000/health`)
- Prüfen Sie, ob Ports 8501 und 8502 frei sind
- Aktivieren Sie die virtuelle Umgebung

### ML-Vorhersagen werden nicht angezeigt

- Mindestens 3 beendete Spiele erforderlich
- Prüfen Sie die Konsole auf Fehler
- Trainieren Sie die Modelle manuell: `python reset_and_retrain.py`

### ChatGPT-Zusammenfassungen funktionieren nicht

- Prüfen Sie, ob `OPENAI_API_KEY` in `.env` gesetzt ist
- Prüfen Sie Ihr OpenAI-Konto auf verfügbares Guthaben
- Ohne API-Key wird eine Standard-Zusammenfassung verwendet

## 📝 Lizenz

Dieses Projekt wurde für das KIP-Projekt entwickelt.

## 👨‍💻 Entwickelt für

**UHC Wygorazzi Wyssachen** - Unihockey Statistik-System

---

**Viel Erfolg mit dem System! 🏒**
