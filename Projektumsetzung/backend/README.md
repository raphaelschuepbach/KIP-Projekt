# Unihockey Stats Backend

FastAPI-Backend für das Unihockey Statistik-System.

## Installation

1. Virtuelle Umgebung erstellen:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# oder
venv\Scripts\activate  # Windows
```

2. Dependencies installieren:
```bash
pip install -r requirements.txt
```

3. Environment-Variablen konfigurieren:
```bash
cp .env.example .env
# .env bearbeiten und DATABASE_URL anpassen
```

4. Datenbank initialisieren:
```bash
python init_players.py
```

## Starten

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Die API ist dann unter `http://localhost:8000` verfügbar.

## API-Dokumentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API-Endpunkte

### Spieler
- `GET /api/players` - Alle Spieler
- `GET /api/players/{id}` - Einzelner Spieler
- `POST /api/players` - Spieler erstellen
- `DELETE /api/players/{id}` - Spieler löschen

### Spiele
- `GET /api/games` - Alle Spiele
- `GET /api/games?status=running` - Filter nach Status
- `GET /api/games/{id}` - Einzelnes Spiel
- `POST /api/games` - Spiel erstellen
- `PATCH /api/games/{id}/status` - Status ändern
- `GET /api/games/{id}/players` - Spieler eines Spiels

### Events
- `POST /api/events` - Event erstellen
- `GET /api/games/{id}/events` - Alle Events eines Spiels
- `POST /api/games/{id}/events/undo` - Letztes Event rückgängig
- `GET /api/games/{id}/statistics` - Statistiken berechnen

### WebSocket
- `WS /ws/games/{game_id}` - Live-Updates für ein Spiel

## Datenbank

Standardmäßig wird SQLite verwendet. Für Produktion PostgreSQL konfigurieren.

### SQLite (Development)
```
DATABASE_URL=sqlite:///./unihockey_stats.db
```

### PostgreSQL (Production)
```
DATABASE_URL=postgresql://user:password@localhost:5432/unihockey_stats
```

## Projektstruktur

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI-App
│   ├── config.py             # Konfiguration
│   ├── database.py           # DB-Setup
│   ├── models/               # SQLAlchemy-Models
│   │   ├── player.py
│   │   ├── game.py
│   │   └── event.py
│   ├── schemas/              # Pydantic-Schemas
│   │   ├── player.py
│   │   ├── game.py
│   │   └── event.py
│   ├── crud/                 # CRUD-Operationen
│   │   ├── player.py
│   │   ├── game.py
│   │   └── event.py
│   ├── api/
│   │   └── routes/           # API-Routes
│   │       ├── players.py
│   │       ├── games.py
│   │       ├── events.py
│   │       └── websocket.py
│   └── websocket/            # WebSocket-Manager
│       └── manager.py
├── requirements.txt
├── init_players.py           # Spieler-Initialisierung
└── README.md
```

