# Backend-Analyse: FastAPI REST-API und WebSocket-Server

Diese Dokumentation beschreibt detailliert den Aufbau und die Funktionsweise des FastAPI-Backends.

---

## 📋 Übersicht

Das Backend ist das zentrale Element des Systems und stellt folgende Funktionen bereit:
- **REST API** für CRUD-Operationen (Spieler, Spiele, Events)
- **WebSocket-Server** für Echtzeit-Updates
- **Datenbank-Verwaltung** mit SQLAlchemy ORM
- **Statistiken-Berechnung** aus Events

**Port**: `8000`  
**Framework**: FastAPI  
**Datenbank**: SQLite (`unihockey.db`)

---

## 🏗️ Architektur

### Komponenten-Struktur

```
backend/
├── app/
│   ├── main.py              # FastAPI-App Initialisierung
│   ├── database.py          # SQLAlchemy Setup
│   ├── config.py            # Konfiguration
│   ├── models/              # SQLAlchemy Models
│   ├── schemas/             # Pydantic Schemas
│   ├── crud/                # CRUD Operations
│   ├── api/routes/          # REST API Routes
│   └── websocket/           # WebSocket Manager
└── unihockey.db             # SQLite Datenbank
```

---

## 🔧 Hauptkomponenten im Detail

### 1. FastAPI-App (`app/main.py`)

#### Initialisierung
```python
app = FastAPI(
    title="Unihockey Stats API",
    version="1.0.0",
    description="API für Unihockey Statistik-System"
)
```

#### CORS Middleware
- **Zweck**: Erlaubt Cross-Origin-Requests (für Development)
- **Konfiguration**: 
  - `allow_origins=["*"]` (in Production einschränken!)
  - `allow_credentials=True`
  - `allow_methods=["*"]`
  - `allow_headers=["*"]`

#### Router-Registrierung
```python
app.include_router(players.router, prefix="/api/players", tags=["players"])
app.include_router(games.router, prefix="/api/games", tags=["games"])
app.include_router(events.router, prefix="/api/events", tags=["events"])
app.include_router(websocket.router, tags=["websocket"])
```

#### Startup-Event
- **Erstellt Datenbank-Tabellen** (`create_tables()`)
- **Initialisiert Standard-Spieler** (falls Datenbank leer)
- **Loggt Status** beim Start

#### Endpoints
- **`GET /health`**: Health-Check
- **`GET /`**: Root-Endpoint mit API-Info
- **`GET /docs`**: Swagger UI (automatisch generiert)
- **`GET /redoc`**: ReDoc (automatisch generiert)

---

### 2. REST API Routes (`app/api/routes/`)

#### 2.1 Players Route (`players.py`)

**Endpoints**:
- `GET /api/players` - Alle Spieler laden
- `GET /api/players/{player_id}` - Einzelnen Spieler laden
- `POST /api/players` - Neuen Spieler erstellen
- `PUT /api/players/{player_id}` - Spieler aktualisieren
- `DELETE /api/players/{player_id}` - Spieler löschen

**Funktionsweise**:
1. Empfängt HTTP-Request
2. Validiert Request mit Pydantic-Schema
3. Ruft CRUD-Operation auf
4. Gibt Response zurück (als Pydantic-Schema)

#### 2.2 Games Route (`games.py`)

**Endpoints**:
- `POST /api/games` - Neues Spiel erstellen
- `GET /api/games` - Alle Spiele laden (optional gefiltert nach Status)
- `GET /api/games/{game_id}` - Einzelnes Spiel mit Details laden
- `PUT /api/games/{game_id}/status` - Spiel-Status aktualisieren
- `DELETE /api/games/{game_id}` - Spiel löschen

**Besonderheiten**:
- `GET /api/games/{game_id}` gibt auch Spieler-Informationen zurück (`GameDetail`)
- Status-Updates triggern WebSocket-Broadcasts

#### 2.3 Events Route (`events.py`)

**Endpoints**:
- `POST /api/events` - Neues Event erstellen
- `GET /api/events/games/{game_id}` - Alle Events eines Spiels laden
- `POST /api/events/games/{game_id}/undo` - Letztes Event rückgängig machen
- `GET /api/events/games/{game_id}/statistics` - Statistiken berechnen

**Besonderheiten**:
- Event-Erstellung triggert **automatisch WebSocket-Broadcast**
- Statistiken werden in Echtzeit berechnet
- Undo-Funktion markiert Event als gelöscht (`is_deleted=True`)

#### 2.4 WebSocket Route (`websocket.py`)

**Endpoint**: `WS /ws/games/{game_id}`

**Funktionsweise**:
1. Client verbindet sich mit `game_id`
2. WebSocket-Verbindung wird akzeptiert
3. Verbindung wird im `ConnectionManager` registriert
4. Ping/Pong-Nachrichten halten Verbindung aktiv
5. Bei Disconnect wird Verbindung entfernt

---

### 3. WebSocket Manager (`app/websocket/manager.py`)

#### ConnectionManager Klasse

**Zweck**: Verwaltet alle WebSocket-Verbindungen pro Spiel

**Datenstruktur**:
```python
active_connections: Dict[int, List[WebSocket]]
# game_id -> Liste von WebSocket-Verbindungen
```

#### Methoden

##### `connect(websocket, game_id)`
- Akzeptiert WebSocket-Verbindung
- Fügt Verbindung zur Liste für `game_id` hinzu
- **Thread-safe**: Jede Verbindung wird separat verwaltet

##### `disconnect(websocket, game_id)`
- Entfernt Verbindung aus der Liste
- Wird automatisch aufgerufen bei Disconnect

##### `broadcast_to_game(game_id, message)`
- Sendet Nachricht an **alle** verbundenen Clients eines Spiels
- **Automatische Bereinigung**: Entfernt getrennte Verbindungen
- **Fehlerbehandlung**: Ignoriert fehlgeschlagene Sends

**Verwendung**:
- Wird automatisch aufgerufen bei Event-Erstellung
- Wird aufgerufen bei Status-Änderungen
- Nachricht-Format: `{"type": "event_created", "event": {...}, "statistics": {...}}`

---

### 4. Database Models (`app/models/`)

#### 4.1 Player Model (`player.py`)

**Tabellenname**: `players`

**Felder**:
- `id`: Integer (Primary Key, Auto-Increment)
- `name`: String (Spieler-Name)
- `role`: Enum (`FIELD_PLAYER` oder `GOALKEEPER`)

**Relationships**: Keine direkten Relationships

#### 4.2 Game Model (`game.py`)

**Tabellenname**: `games`

**Felder**:
- `id`: Integer (Primary Key, Auto-Increment)
- `opponent_name`: String (Gegner-Name)
- `game_date`: DateTime (Spiel-Datum)
- `status`: Enum (`SETUP`, `RUNNING`, `PAUSED`, `FINISHED`)
- `current_time`: Integer (Spielzeit in Sekunden)
- `narrative_summary`: String (optional, Spielzusammenfassung)

**Relationships**:
- `game_players`: One-to-Many zu `GamePlayer`
- `events`: One-to-Many zu `Event`

#### 4.3 Event Model (`event.py`)

**Tabellenname**: `events`

**Felder**:
- `id`: Integer (Primary Key, Auto-Increment)
- `game_id`: Integer (Foreign Key zu `games`)
- `event_type`: String (z.B. "goal", "assist", "penalty", etc.)
- `player_id`: Integer (optional, Foreign Key zu `players`)
- `line_number`: Integer (optional, 1-3)
- `game_time`: Integer (Spielzeit in Sekunden)
- `timestamp`: DateTime (Erstellungs-Zeitpunkt)
- `is_deleted`: Boolean (für Undo-Funktion)
- `assist_player_id`: Integer (optional, für Assists)

**Relationships**:
- `game`: Many-to-One zu `Game`
- `player`: Many-to-One zu `Player` (optional)

#### 4.4 GamePlayer Model (`game.py`)

**Tabellenname**: `game_players`

**Felder**:
- `id`: Integer (Primary Key, Auto-Increment)
- `game_id`: Integer (Foreign Key zu `games`)
- `player_id`: Integer (Foreign Key zu `players`)
- `line_number`: Integer (1-3)
- `is_active`: Boolean

**Zweck**: Verknüpft Spieler mit Spielen und speichert Linien-Zuordnung

---

### 5. CRUD Operations (`app/crud/`)

#### 5.1 Player CRUD (`player.py`)

**Funktionen**:
- `create_player()`: Erstellt neuen Spieler
- `get_player()`: Lädt Spieler nach ID
- `get_all_players()`: Lädt alle Spieler
- `update_player()`: Aktualisiert Spieler
- `delete_player()`: Löscht Spieler

#### 5.2 Game CRUD (`game.py`)

**Funktionen**:
- `create_game()`: Erstellt neues Spiel mit Spieler-Zuordnungen
- `get_game()`: Lädt Spiel mit Details
- `get_all_games()`: Lädt alle Spiele (optional gefiltert)
- `update_game_status()`: Aktualisiert Spiel-Status
- `get_game_players()`: Lädt Spieler-Zuordnungen für ein Spiel
- `delete_game()`: Löscht Spiel

**Besonderheiten**:
- `create_game()` erstellt automatisch `GamePlayer`-Einträge
- Status-Updates können WebSocket-Broadcasts triggern

#### 5.3 Event CRUD (`event.py`)

**Funktionen**:
- `create_event()`: Erstellt neues Event
- `get_game_events()`: Lädt alle Events eines Spiels
- `undo_latest_event()`: Macht letztes Event rückgängig
- `get_event_statistics()`: Berechnet Statistiken

**Besonderheiten**:
- `create_event()` triggert **automatisch WebSocket-Broadcast**
- Broadcast enthält Event-Daten und aktualisierte Statistiken
- `undo_latest_event()` markiert Event als gelöscht (`is_deleted=True`)
- `get_event_statistics()` berechnet:
  - Spieler-Statistiken (Tore, Assists, Plus/Minus)
  - Team-Statistiken
  - Linien-Statistiken (Plus/Minus pro Linie)

---

### 6. Database Setup (`app/database.py`)

#### SQLAlchemy Engine

```python
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False}  # Für SQLite
)
```

**Konfiguration**:
- **SQLite**: Standard (`sqlite:///unihockey.db`)
- **PostgreSQL**: Möglich via `DATABASE_URL` in `.env`

#### Session Factory

```python
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
```

#### Dependency Injection

```python
def get_db():
    """Dependency für DB-Session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**Verwendung**: Wird als `Depends(get_db)` in Routes verwendet

#### Tabellen-Erstellung

```python
def create_tables():
    """Erstellt alle Tabellen"""
    Base.metadata.create_all(bind=engine)
```

**Aufruf**: Beim Startup-Event der FastAPI-App

---

### 7. Schemas (`app/schemas/`)

#### Pydantic-Schemas für Request/Response-Validierung

**Player Schemas**:
- `PlayerCreate`: Für POST-Requests
- `PlayerResponse`: Für GET-Responses

**Game Schemas**:
- `GameCreate`: Für POST-Requests
- `GameSetup`: Für Spiel-Erstellung (mit Spieler-Zuordnungen)
- `GameResponse`: Für GET-Responses
- `GameDetail`: Für detaillierte Spiel-Informationen
- `GamePlayerInfo`: Für Spieler-Informationen in GameDetail

**Event Schemas**:
- `EventCreate`: Für POST-Requests
- `EventResponse`: Für GET-Responses

**Vorteile**:
- Automatische Validierung
- Type-Safety
- Dokumentation (Swagger UI)

---

## 🔄 Datenfluss

### Event-Erstellung

```
1. Client sendet POST /api/events
   ↓
2. Route validiert Request (Pydantic)
   ↓
3. CRUD-Operation erstellt Event in DB
   ↓
4. CRUD-Operation berechnet Statistiken
   ↓
5. CRUD-Operation sendet WebSocket-Broadcast
   ↓
6. Alle verbundenen Clients erhalten Update
```

### WebSocket-Kommunikation

```
1. Client verbindet sich: WS /ws/games/{game_id}
   ↓
2. ConnectionManager registriert Verbindung
   ↓
3. Bei Event-Erstellung: broadcast_to_game()
   ↓
4. Alle Clients erhalten JSON-Nachricht:
   {
     "type": "event_created",
     "event": {...},
     "statistics": {...}
   }
```

---

## 📊 Statistiken-Berechnung

### Implementierung (`app/crud/event.py`)

**Funktion**: `get_event_statistics(game_id)`

**Berechnet**:
1. **Spieler-Statistiken**:
   - Tore pro Spieler
   - Assists pro Spieler
   - Plus/Minus pro Spieler
   - Strafen pro Spieler

2. **Team-Statistiken**:
   - Gesamt-Tore
   - Gesamt-Assists
   - Gesamt-Plus/Minus

3. **Linien-Statistiken**:
   - Plus/Minus pro Linie (aus `LINE_PLUS`/`LINE_MINUS` Events)
   - Tore pro Linie

**Wichtig**: 
- Berücksichtigt nur nicht-gelöschte Events (`is_deleted=False`)
- `line_plus_minus` wird **nur** aus `LINE_PLUS`/`LINE_MINUS` Events berechnet
- Spieler-spezifische Plus/Minus-Events tragen **nicht** zu `line_plus_minus` bei

---

## 🔐 Sicherheit

### Aktuelle Implementierung
- **CORS**: Offen für alle Origins (nur für Development!)
- **Keine Authentifizierung**: Alle Endpoints sind öffentlich
- **Keine Rate-Limiting**: Unbegrenzte Requests möglich

### Empfehlungen für Production
- CORS auf spezifische Origins einschränken
- JWT-Authentifizierung implementieren
- Rate-Limiting hinzufügen
- HTTPS verwenden

---

## 🚀 Performance

### Optimierungen
- **SQLAlchemy Session Management**: Automatisches Connection-Pooling
- **WebSocket Connection Pooling**: Effiziente Verbindungs-Verwaltung
- **Lazy Loading**: Relationships werden nur bei Bedarf geladen

### Skalierbarkeit
- **SQLite**: Für kleine bis mittlere Anwendungen ausreichend
- **PostgreSQL**: Für größere Anwendungen empfohlen
- **WebSocket**: Unterstützt mehrere gleichzeitige Verbindungen pro Spiel

---

## ✅ Zusammenfassung

Das Backend ist **vollständig funktionsfähig** und bietet:
- ✅ REST API für alle CRUD-Operationen
- ✅ WebSocket für Echtzeit-Updates
- ✅ Automatische Statistiken-Berechnung
- ✅ Datenbank-Verwaltung mit SQLAlchemy
- ✅ Request/Response-Validierung mit Pydantic
- ✅ Automatische API-Dokumentation (Swagger UI)

**Nächste Schritte für Production**:
- Authentifizierung implementieren
- CORS einschränken
- Rate-Limiting hinzufügen
- PostgreSQL-Migration (optional)

