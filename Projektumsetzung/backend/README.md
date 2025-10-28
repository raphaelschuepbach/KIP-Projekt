# Unihockey Stats Backend

FastAPI Backend für die Unihockey-Statistik-App.

## Features

- **REST API** für Player, Games und Events
- **WebSocket** für Live-Updates
- **PostgreSQL** Datenbank mit SQLAlchemy
- **Automatische API-Dokumentation** (Swagger UI)
- **CORS-Unterstützung** für Frontend-Integration

## Quick Start

### 1. Requirements installieren
```bash
pip install -r requirements.txt
```

### 2. Backend starten
```bash
python start_backend.py
```

### 3. API testen
```bash
python test_api.py
```

## API Endpoints

### Health Check
- `GET /health` - Server-Status

### Players
- `GET /api/players` - Alle Spieler
- `GET /api/players/{id}` - Einzelner Spieler
- `POST /api/players` - Neuen Spieler erstellen
- `DELETE /api/players/{id}` - Spieler löschen

### Games
- `POST /api/games` - Neues Spiel erstellen
- `GET /api/games` - Alle Spiele
- `GET /api/games/{id}` - Spiel mit Details
- `PATCH /api/games/{id}/status` - Status ändern
- `GET /api/games/{id}/players` - Spieler des Spiels

### Events
- `POST /api/events` - Neues Event erstellen
- `GET /api/games/{id}/events` - Events eines Spiels
- `POST /api/games/{id}/events/undo` - Letztes Event rückgängig
- `GET /api/games/{id}/statistics` - Statistiken

### WebSocket
- `WS /ws/games/{id}` - Live-Updates für ein Spiel

## Datenbank Setup

### PostgreSQL (Empfohlen)
1. PostgreSQL installieren
2. Datenbank erstellen: `CREATE DATABASE unihockey_stats;`
3. `.env` Datei anpassen:
```
DATABASE_URL=postgresql://username:password@localhost:5432/unihockey_stats
```

### SQLite (Development)
```bash
# .env Datei anpassen:
DATABASE_URL=sqlite:///./unihockey_stats.db
```

## API Dokumentation

Nach dem Start des Servers:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Event-Typen

- `goal` - Tor
- `assist` - Assist
- `plus` - Plus
- `minus` - Minus
- `penalty` - Strafe
- `bully_won` - Bully gewonnen
- `bully_lost` - Bully verloren
- `powerplay_plus` - Powerplay Plus
- `powerplay_minus` - Powerplay Minus
- `boxplay_plus` - Boxplay Plus
- `boxplay_minus` - Boxplay Minus
- `line_plus` - Linie Plus
- `line_minus` - Linie Minus

## WebSocket Messages

### Event Created
```json
{
  "type": "event_created",
  "event": { ... },
  "statistics": { ... }
}
```

### Event Deleted
```json
{
  "type": "event_deleted",
  "event": { ... },
  "statistics": { ... }
}
```