# Unihockey Statistik-System

Vollständiges Unihockey-Statistik-System mit zwei Dashboards und FastAPI-Backend.

## Projekt-Übersicht

Dieses Projekt besteht aus drei Hauptkomponenten:

1. **Backend (FastAPI)** - REST-API und WebSocket für Datenverwaltung
2. **Dashboard 1: Spiel-Interface** - Datenerfassung während des Spiels
3. **Dashboard 2: Liveticker** - Live-Anzeige, Statistiken, KI-Vorhersagen

## Projektstruktur

```
KIP-Projekt/
├── backend/                          # FastAPI Backend
│   ├── app/
│   │   ├── main.py                   # FastAPI-App
│   │   ├── models/                   # SQLAlchemy-Models
│   │   ├── schemas/                  # Pydantic-Schemas
│   │   ├── crud/                     # CRUD-Operationen
│   │   ├── api/routes/               # API-Routes
│   │   └── websocket/                # WebSocket-Manager
│   ├── requirements.txt
│   ├── init_players.py              # Spieler-Initialisierung
│   └── README.md
│
├── dashboard_game_interface/         # Spiel-Interface-Dashboard
│   ├── app.py                        # Haupt-Dash-App
│   ├── layout/                       # Layout-Komponenten
│   ├── callbacks/                   # Dash-Callbacks
│   ├── services/                    # Services
│   ├── utils/                       # Utilities
│   ├── requirements.txt
│   └── README.md
│
├── dashboard_liveticker/             # Liveticker-Dashboard
│   ├── app.py                        # Haupt-Dash-App
│   ├── layout/                       # Layout-Komponenten
│   ├── callbacks/                   # Dash-Callbacks
│   ├── services/                    # Services
│   ├── utils/                       # Utilities
│   ├── ml/                          # ML-Module (geplant)
│   ├── requirements.txt
│   └── README.md
│
└── Unihockey_Dashboard_Blueprint.md  # Vollständiger Blueprint
```

## Quick Start

### 1. Backend starten

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# oder
venv\Scripts\activate  # Windows

pip install -r requirements.txt
python init_players.py  # Initialisiert Spieler
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Backend läuft auf: `http://localhost:8000`

### 2. Spiel-Interface-Dashboard starten

```bash
cd dashboard_game_interface
python -m venv venv
source venv/bin/activate  # Linux/Mac
# oder
venv\Scripts\activate  # Windows

pip install -r requirements.txt
python app.py
```

Dashboard läuft auf: `http://localhost:8501`

### 3. Liveticker-Dashboard starten

```bash
cd dashboard_liveticker
python -m venv venv
source venv/bin/activate  # Linux/Mac
# oder
venv\Scripts\activate  # Windows

pip install -r requirements.txt
python app.py
```

Dashboard läuft auf: `http://localhost:8502`

## Features

### Backend
- ✅ REST-API für Players, Games, Events
- ✅ WebSocket für Live-Updates
- ✅ Statistik-Berechnung
- ✅ Event-Undo-Funktion

### Spiel-Interface-Dashboard
- ✅ Spiel-Setup mit Spieler-Auswahl
- ✅ Timer mit automatischen Phasenwechseln
- ✅ Event-Erfassung (Basis)
- ✅ Rückgängig-Funktion
- ⏳ Offline-Modus (geplant)
- ⏳ WebSocket-Integration (geplant)

### Liveticker-Dashboard
- ✅ Live-Event-Timeline
- ✅ Auto-Update alle 2 Sekunden
- ✅ Basis-Statistiken
- ⏳ Vollständige Statistik-Grafiken (teilweise)
- ⏳ KI-Vorhersagen (geplant)
- ⏳ PDF-Generator (geplant)
- ⏳ WebSocket-Integration (geplant)

## API-Dokumentation

Nach dem Starten des Backends:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Konfiguration

### Backend
Kopiere `.env.example` zu `.env` und passe an:
```env
DATABASE_URL=sqlite:///./unihockey_stats.db  # oder PostgreSQL
HOST=0.0.0.0
PORT=8000
```

### Dashboard Game Interface
```env
BACKEND_URL=http://localhost:8000
WS_URL=ws://localhost:8000
LOCAL_DB_PATH=./local_game_interface.db
SYNC_INTERVAL=5
```

### Dashboard Liveticker
```env
BACKEND_URL=http://localhost:8000
WS_URL=ws://localhost:8000
UPDATE_INTERVAL=2
ML_MODEL_PATH=./ml/model.pkl
```

## Nächste Schritte

Die folgenden Features sind geplant:

- [ ] Offline-Modus für Spiel-Interface
- [ ] WebSocket-Integration für beide Dashboards
- [ ] Vollständige Statistik-Grafiken
- [ ] KI-Vorhersagen mit scikit-learn
- [ ] PDF-Generator für Spielberichte
- [ ] UI-Polishing und Error-Handling

## Dokumentation

- [Backend README](backend/README.md)
- [Dashboard Game Interface README](dashboard_game_interface/README.md)
- [Dashboard Liveticker README](dashboard_liveticker/README.md)
- [Vollständiger Blueprint](Unihockey_Dashboard_Blueprint.md)

## Entwickelt für

KIP-Projekt - Unihockey Statistik-System
