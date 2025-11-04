# Unihockey Dashboard Blueprint

## Projekt-Übersicht

Dieses Dokument beschreibt den vollständigen Blueprint für zwei unabhängige Dashboards für ein Unihockey-Statistik-System basierend auf Plotly Dash:

1. **Spiel-Interface-Dashboard** - Datenerfassung während des Spiels (ersetzt Android-App)
2. **Liveticker-Dashboard** - Live-Anzeige, Vorhersagen, Statistiken und Spielzusammenfassungen

Beide Dashboards kommunizieren mit einem FastAPI-Backend über REST-API und WebSockets.

---

## Architektur-Übersicht

### Technologie-Stack

**Backend (bestehend):**
- FastAPI (Python 3.11+)
- SQLAlchemy + PostgreSQL
- WebSockets für Live-Updates
- REST-API mit folgenden Endpunkten:
  - `/api/players` - Spieler-Verwaltung
  - `/api/games` - Spiel-Verwaltung
  - `/api/events` - Event-Erfassung
  - `/ws/games/{game_id}` - WebSocket für Live-Updates

**Dashboards:**
- **Dash (Plotly Dash)** - beide Dashboards
- **Dash Bootstrap Components (dbc)** - UI-Komponenten
- **Plotly** - interaktive Grafiken
- **Pandas** - Datenverarbeitung
- **WebSocket-Client** - Live-Updates via `dash-extensions` oder `websockets`
- **SQLite** - lokale Offline-Datenbank (nur Spiel-Interface)

**KI/ML-Module:**
- scikit-learn für Vorhersagen
- Feature-Engineering-Pipeline

**PDF-Generator:**
- ReportLab oder WeasyPrint

---

## Projektstruktur

```
kip-projekt/
├── backend/                           # FastAPI Backend (bestehend)
│   ├── app/
│   │   ├── main.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── crud/
│   │   ├── api/routes/
│   │   └── websocket/
│   └── requirements.txt
│
├── dashboard_game_interface/          # Spiel-Interface-Dashboard (Dash)
│   ├── app.py                         # Haupt-Dash-App
│   ├── config.py                     # Konfiguration
│   ├── layout/
│   │   ├── __init__.py
│   │   ├── game_setup_layout.py      # Spiel-Setup-Layout
│   │   ├── game_play_layout.py       # Spiel-Datenerfassung-Layout
│   │   └── game_summary_layout.py    # Spiel-Zusammenfassung-Layout
│   ├── components/
│   │   ├── __init__.py
│   │   ├── timer.py                  # Timer-Komponente (Dash-Component)
│   │   ├── player_buttons.py         # Spieler-Button-Grid (dbc Buttons)
│   │   ├── event_dialog.py           # Event-Auswahl-Modal (dbc Modal)
│   │   └── offline_indicator.py     # Offline-Status-Anzeige
│   ├── callbacks/
│   │   ├── __init__.py
│   │   ├── timer_callbacks.py        # Timer-Callbacks
│   │   ├── event_callbacks.py        # Event-Erfassungs-Callbacks
│   │   └── game_callbacks.py         # Spiel-Management-Callbacks
│   ├── services/
│   │   ├── __init__.py
│   │   ├── api_client.py             # REST-API-Client
│   │   ├── websocket_client.py       # WebSocket-Client
│   │   ├── local_db.py                # SQLite für Offline
│   │   └── sync_manager.py            # Synchronisation
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── game_phases.py            # Spielphasen-Logik
│   │   └── event_types.py             # Event-Typen-Enum
│   ├── static/                        # Statische Assets (CSS, JS)
│   │   └── styles.css
│   ├── requirements.txt
│   └── README.md
│
├── dashboard_liveticker/              # Liveticker-Dashboard (Dash)
│   ├── app.py                         # Haupt-Dash-App
│   ├── config.py                     # Konfiguration
│   ├── layout/
│   │   ├── __init__.py
│   │   ├── liveticker_layout.py      # Liveticker-Layout
│   │   ├── statistics_layout.py      # Statistik-Layout
│   │   ├── predictions_layout.py     # KI-Vorhersagen-Layout
│   │   └── game_report_layout.py     # Spielbericht-Layout
│   ├── components/
│   │   ├── __init__.py
│   │   ├── event_timeline.py         # Event-Timeline (Dash-HTML)
│   │   ├── stat_charts.py            # Statistik-Grafiken (Plotly)
│   │   └── prediction_display.py     # Vorhersage-Anzeige
│   ├── callbacks/
│   │   ├── __init__.py
│   │   ├── liveticker_callbacks.py   # Liveticker-Updates
│   │   ├── statistics_callbacks.py   # Statistik-Updates
│   │   ├── websocket_callbacks.py    # WebSocket-Integration
│   │   └── predictions_callbacks.py  # KI-Vorhersage-Updates
│   ├── services/
│   │   ├── __init__.py
│   │   ├── api_client.py             # REST-API-Client
│   │   ├── websocket_client.py       # WebSocket-Client
│   │   ├── statistics.py             # Statistik-Berechnung
│   │   └── pdf_generator.py          # PDF-Generator
│   ├── ml/
│   │   ├── __init__.py
│   │   ├── feature_engineering.py    # Feature-Engineering
│   │   ├── prediction_model.py       # ML-Modell
│   │   └── model_training.py         # Modell-Training
│   ├── static/                        # Statische Assets
│   │   └── styles.css
│   ├── requirements.txt
│   └── README.md
│
└── shared/                            # Geteilte Module (optional)
    ├── __init__.py
    ├── models/                        # Gemeinsame Datenmodelle
    │   └── __init__.py
    └── config.py                      # Gemeinsame Konfiguration
```

---

## Dashboard 1: Spiel-Interface-Dashboard

### Übersicht

Das Spiel-Interface-Dashboard ersetzt die ursprünglich geplante Android-App und bietet alle Funktionen zur Datenerfassung während eines Unihockey-Spiels.

### Funktionen

#### 1. Spiel-Setup (`game_setup_layout.py`)

**Ziel:** Spiel erstellen mit Spieler-Auswahl und Linienzuordnung

**Layout-Komponenten:**
- Input-Feld für Gegnername (dbc.Input)
- Spieler-Liste (dbc.Card für jeden Spieler)
- Checkboxen für Spieler-Auswahl
- Filter-Chips für Linienzuordnung (1, 2, 3) oder Torhüter-Markierung
- "Spiel starten"-Button (dbc.Button)

**Callbacks (`game_callbacks.py`):**
- `create_game_callback`: Lädt Spieler-Liste von API
- `toggle_player_selection`: Speichert Auswahl im Dash State
- `assign_line_number`: Speichert Linienzuordnung
- `submit_game_setup`: POST /api/games - erstellt Spiel und navigiert zu Game-Play

**Farbcodierung:**
- Linie 1: Blau (`#2196F3`)
- Linie 2: Grün (`#4CAF50`)
- Linie 3: Orange (`#FF9800`)
- Torhüter: Grau (`#9E9E9E`)

**API-Calls:**
- GET `/api/players` - Laden aller Spieler
- POST `/api/games` - Spiel erstellen mit Body:
  ```json
  {
    "opponent_name": "string",
    "game_date": "2024-01-01T12:00:00Z",
    "players": [
      {"player_id": 1, "line_number": 1},
      {"player_id": 2, "line_number": null}  // Torhüter
    ]
  }
  ```

#### 2. Timer-Management (`timer.py` + `timer_callbacks.py`)

**Ziel:** Spielzeit-Anzeige mit automatischen Phasenwechseln

**Timer-Komponente:**
- Große Zeit-Anzeige (dbc.Card mit großem Text)
- Phasen-Anzeige (Erste Halbzeit, Pause, Zweite Halbzeit, Verlängerung)
- Start/Pause/Weiter-Buttons
- Automatische Pause bei 20:00

**Phasen-Logik (`utils/game_phases.py`):**
```python
def get_game_phase(seconds: int) -> str:
    """Gibt aktuelle Spielphase zurück"""
    if seconds < 1200:  # 0-20:00
        return "FIRST_HALF"
    elif seconds < 1800:  # 20:00-30:00
        return "PAUSE"
    elif seconds < 3000:  # 30:00-50:00
        return "SECOND_HALF"
    else:  # > 50:00
        return "OVERTIME"

def format_game_time(seconds: int) -> str:
    """Formatiert Spielzeit als MM:SS"""
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes:02d}:{secs:02d}"
```

**Timer-Callbacks (`callbacks/timer_callbacks.py`):**
- `start_timer_callback`: Startet Interval-Component (alle 1 Sekunde)
- `update_timer_callback`: Inkrementiert Spielzeit, checkt Phasenwechsel
- `pause_timer_callback`: Stoppt Interval-Component
- `auto_pause_callback`: Pausiert automatisch bei 1200 Sekunden

**Timer-Implementierung mit Dash:**
- Verwendung von `dcc.Interval` für periodische Updates
- State-Speicherung in `dcc.Store` für Spielzeit
- Backend-Sync bei Status-Änderungen (PATCH `/api/games/{id}/status`)

**Farbcodierung nach Phase:**
- Erste Halbzeit: Blau (`#E3F2FD`)
- Pause: Gelb (`#FFF9C4`)
- Zweite Halbzeit: Grün (`#E8F5E9`)
- Verlängerung: Rot (`#FFEBEE`)

#### 3. Event-Erfassung (`player_buttons.py` + `event_callbacks.py`)

**Ziel:** Events während des Spiels erfassen

**Spieler-Button-Grid:**
- Responsive Grid (dbc.Row + dbc.Col) mit Spieler-Buttons
- Jeder Button zeigt: Spielername, Linie (L1/L2/L3/T), Farbe nach Linie
- Kategorisierte Button-Gruppen:
  - **Primär-Events:** Tore, Assists (große Buttons, dbc.Button, variant="primary")
  - **Basis-Events:** Plus, Minus (dbc.Button, variant="secondary")
  - **Spezial-Events:** Strafen, Bully, Powerplay, Boxplay (dbc.Button, variant="outline")

**Event-Dialog (`components/event_dialog.py`):**
- dbc.Modal für Event-Auswahl
- Kategorisierte Event-Buttons:
  ```
  Tore/Assists:
  - Tor
  - Assist
  
  Basis:
  - Plus
  - Minus
  
  Spezial:
  - Strafe
  - Bully gewonnen
  - Bully verloren
  - Powerplay Plus
  - Powerplay Minus
  - Boxplay Plus
  - Boxplay Minus
  - Linie Plus
  - Linie Minus
  ```

**Event-Callbacks (`callbacks/event_callbacks.py`):**
- `player_button_clicked`: Öffnet Event-Dialog
- `event_selected`: Erfasst Event via API
- `event_recorded_success`: Aktualisiert Event-Liste, schließt Dialog

**Event-Typen (`utils/event_types.py`):**
```python
from enum import Enum

class EventType(str, Enum):
    GOAL = "goal"
    ASSIST = "assist"
    PLUS = "plus"
    MINUS = "minus"
    PENALTY = "penalty"
    BULLY_WON = "bully_won"
    BULLY_LOST = "bully_lost"
    POWERPLAY_PLUS = "powerplay_plus"
    POWERPLAY_MINUS = "powerplay_minus"
    BOXPLAY_PLUS = "boxplay_plus"
    BOXPLAY_MINUS = "boxplay_minus"
    LINE_PLUS = "line_plus"
    LINE_MINUS = "line_minus"
```

**API-Call:**
- POST `/api/events` mit Body:
  ```json
  {
    "game_id": 1,
    "player_id": 5,  // optional
    "line_number": 1,  // optional
    "event_type": "goal",
    "game_time": 1234  // Sekunden seit Spielstart
  }
  ```

**Spezial-Regeln:**
- Events nach 50:00 werden auf 2400 Sekunden (40:00) geloggt
- Boxplay/Powerplay nur bei bestimmten Spielsituationen möglich
- Validierung im Backend

#### 4. Rückgängig-Funktion

**Undo-Button:**
- dbc.Button (variant="danger", size="sm")
- Bestätigungsdialog (dbc.Modal mit Bestätigung)
- POST `/api/games/{game_id}/events/undo`
- Soft-Delete (is_deleted=True) - Event bleibt in Datenbank

**Callback:**
- `undo_event_callback`: Ruft API auf, aktualisiert Event-Liste

#### 5. Offline-Funktionalität (`services/local_db.py` + `services/sync_manager.py`)

**Lokale SQLite-Datenbank:**
- Gleiche Struktur wie PostgreSQL
- Zusätzliche Felder: `synced_to_server` (Boolean), `server_id` (Integer, nullable)

**Sync-Manager:**
- Periodischer Sync (alle 5 Sekunden) wenn Online
- Push: Sende lokale Events → Server
- Pull: Hole neue Events vom Server
- Konflikt-Auflösung: Server-version hat Priorität (Last-Write-Wins)

**Offline-Indikator (`components/offline_indicator.py`):**
- dbc.Badge mit Status (Online/Offline)
- Farbcodierung: Grün (Online), Rot (Offline)

**Implementation:**
```python
# services/sync_manager.py
class SyncManager:
    def __init__(self, api_client, local_db):
        self.api_client = api_client
        self.local_db = local_db
    
    async def sync_pending_events(self):
        """Synchronisiert lokale Events zum Server"""
        pending = self.local_db.get_pending_events()
        for event in pending:
            try:
                response = await self.api_client.create_event(event)
                self.local_db.mark_synced(event.id, response['id'])
            except Exception as e:
                # Bleibt pending für nächsten Sync
                pass
    
    async def pull_new_events(self, game_id, last_sync_time):
        """Holt neue Events vom Server"""
        events = await self.api_client.get_events_since(game_id, last_sync_time)
        for event in events:
            self.local_db.insert_or_update(event)
```

#### 6. Spiel beenden

**Finish-Button:**
- dbc.Button (variant="danger")
- Bestätigungsdialog
- PATCH `/api/games/{id}/status` mit `status: "finished"`
- Navigation zu Zusammenfassung (`game_summary_layout.py`)

---

## Dashboard 2: Liveticker-Dashboard

### Übersicht

Das Liveticker-Dashboard bietet Live-Updates, Statistiken, KI-Vorhersagen und Spielzusammenfassungen für Zuschauer und Trainer.

### Funktionen

#### 1. Spiel-Auswahl

**Layout-Komponente:**
- dbc.Select oder dbc.DropdownMenu für Spiel-Auswahl
- Filter nach Status (Alle, Laufend, Beendet)
- Auto-Auswahl des laufenden Spiels

**Callback:**
- `game_selection_callback`: Lädt Spiel-Details und Events

**API-Call:**
- GET `/api/games?status=running` - Laufende Spiele
- GET `/api/games/{id}` - Spiel-Details

#### 2. Liveticker (`components/event_timeline.py`)

**Event-Timeline:**
- Chronologische Event-Liste (neueste oben oder unten)
- Event-Karten (dbc.Card) mit:
  - Event-Icon (Tor, Assist, etc.)
  - Spielzeit (MM:SS)
  - Spielername (falls vorhanden)
  - Event-Typ (farbcodiert)
  - Linien-Info (falls vorhanden)

**Auto-Scroll:**
- Automatisches Scrollen zu neuestem Event
- `dcc.Interval` für regelmäßige Updates (alle 2 Sekunden)

**Farbcodierung:**
- Tor: Grün
- Assist: Blau
- Plus: Hellgrün
- Minus: Rot
- Strafe: Orange
- Bully: Lila
- Powerplay/Boxplay: Gelb

**Callback (`callbacks/liveticker_callbacks.py`):**
- `update_liveticker_callback`: Holt neue Events, aktualisiert Timeline

**API-Call:**
- GET `/api/games/{id}/events` - Alle Events eines Spiels

#### 3. WebSocket-Integration (`callbacks/websocket_callbacks.py`)

**WebSocket-Client:**
- Verwendung von `websockets` oder `dash-extensions`
- Verbindung zu `ws://localhost:8000/ws/games/{game_id}`
- Live-Updates ohne Polling

**Implementation:**
```python
# services/websocket_client.py
import websockets
import asyncio
import json

class WebSocketClient:
    def __init__(self, url, callback):
        self.url = url
        self.callback = callback
        self.websocket = None
    
    async def connect(self):
        """Stellt WebSocket-Verbindung her"""
        try:
            self.websocket = await websockets.connect(self.url)
            await self.listen()
        except Exception as e:
            # Fallback zu Polling
            pass
    
    async def listen(self):
        """Hört auf WebSocket-Nachrichten"""
        async for message in self.websocket:
            data = json.loads(message)
            if data['type'] == 'event_created':
                self.callback(data['event'])
```

**Dash-Integration:**
- WebSocket in separatem Thread laufen lassen
- Callback aktualisiert Dash-State (`dcc.Store`)
- Dash-Callbacks reagieren auf State-Änderungen

#### 4. Statistik-Grafiken (`components/stat_charts.py`)

**Plotly-Grafiken:**

**Spieler-Statistiken:**
- Balkendiagramm (go.Bar): Tore pro Spieler
- Balkendiagramm: Assists pro Spieler
- Balkendiagramm: Plus/Minus pro Spieler
- Horizontal-Balkendiagramm für bessere Lesbarkeit

**Linien-Statistiken:**
- Balkendiagramm: Plus/Minus pro Linie (L1, L2, L3)
- Farbcodierung nach Linie

**Team-Statistiken:**
- Kreisdiagramm: Powerplay vs. Boxplay Erfolgsrate
- Balkendiagramm: Bully-Quote pro Spieler

**Timeline-Grafik:**
- Scatter-Plot: Events über Zeit
- X-Achse: Spielzeit (0-40:00)
- Y-Achse: Event-Typen
- Farbcodierung nach Event-Typ

**Callback (`callbacks/statistics_callbacks.py`):**
- `update_statistics_callback`: Holt Statistiken von API, aktualisiert Grafiken
- GET `/api/games/{id}/statistics` - Berechnete Statistiken

**Statistik-Berechnung (`services/statistics.py`):**
- Nutzt Backend-API für Statistik-Berechnung
- Alternativ: Client-seitige Berechnung mit Pandas

#### 5. KI-Vorhersagen (`ml/prediction_model.py` + `callbacks/predictions_callbacks.py`)

**Feature-Engineering (`ml/feature_engineering.py`):**
```python
def extract_features(game_data, events):
    """Extrahiert Features für Vorhersage"""
    features = {
        'current_score_diff': calculate_score_diff(events),
        'time_elapsed': game_data['current_time'],
        'shots_on_goal': count_events(events, 'goal'),
        'penalties': count_events(events, 'penalty'),
        'powerplay_opportunities': count_powerplay_events(events),
        'player_performance': calculate_player_performance(events),
        'momentum': calculate_momentum(events)  # Letzte N Minuten
    }
    return features
```

**ML-Modell (`ml/prediction_model.py`):**
- scikit-learn-Modell (z.B. RandomForestClassifier oder LogisticRegression)
- Vorhersagen:
  - Siegwahrscheinlichkeit (0-100%)
  - Wahrscheinlichkeit nächstes Tor (welcher Spieler)
  - Vorhersage Finalstand

**Vorhersage-Anzeige (`components/prediction_display.py`):**
- dbc.Card mit Vorhersage-Ergebnissen
- Progress-Bar für Wahrscheinlichkeiten
- Erklärung der Faktoren

**Callback (`callbacks/predictions_callbacks.py`):**
- `update_predictions_callback`: Holt Features, führt Vorhersage aus, aktualisiert Anzeige
- Wird bei jedem neuen Event aufgerufen

**Modell-Training (`ml/model_training.py`):**
- Training mit historischen Daten (falls verfügbar)
- Modell-Serialisierung (joblib)
- Modell-Laden in App

#### 6. Spielzusammenfassung (`layout/game_report_layout.py`)

**PDF-Generator (`services/pdf_generator.py`):**
- ReportLab für PDF-Generierung
- Inhalt:
  - Spiel-Info (Gegner, Datum, Finalstand)
  - Vollständige Event-Liste
  - Statistiken (Tabellen + Grafiken)
  - KI-Vorhersage-Ergebnisse
  - Team-Übersicht

**PDF-Download:**
- dbc.Button zum PDF-Download
- GET `/api/games/{id}/report` - Generiert PDF, gibt Download-Link zurück
- Oder: Client-seitige PDF-Generierung

**Layout:**
- Zusammenfassungs-Seite mit allen Statistiken
- Download-Button prominent platziert

---

## Implementierungs-Phasen

### Phase 1: Spiel-Interface-Dashboard - Basis-Setup

**Ziel:** Funktionsfähiges Dash-App mit Navigation

**Tasks:**
1. Projekt-Setup:
   - Ordnerstruktur erstellen
   - `requirements.txt` mit Dash, dbc, plotly, requests
   - `app.py` mit Basis-Layout

2. Multi-Page-Navigation:
   - URL-Routing mit Dash
   - Layouts für Setup, Play, Summary

3. API-Client (`services/api_client.py`):
   - REST-Client mit `requests`
   - GET/POST/PATCH-Methoden
   - Error-Handling

4. Spiel-Setup-Seite:
   - Spieler-Liste laden (GET /api/players)
   - UI für Spieler-Auswahl und Linienzuordnung
   - Spiel erstellen (POST /api/games)

**Deliverables:**
- Funktionsfähiges Dashboard mit Spiel-Setup
- Navigation zu Game-Play-Seite

---

### Phase 2: Timer-Implementierung

**Ziel:** Vollständiger Timer mit Phasen-Management

**Tasks:**
1. Timer-Komponente (`components/timer.py`):
   - Layout mit Zeit-Anzeige
   - Phasen-Anzeige mit Farbcodierung

2. Timer-Callbacks (`callbacks/timer_callbacks.py`):
   - `dcc.Interval` für Updates
   - State-Management (`dcc.Store`)
   - Start/Pause/Resume-Logik
   - Automatische Phasenwechsel
   - Auto-Pause bei 20:00

3. Backend-Sync:
   - PATCH /api/games/{id}/status bei Status-Änderungen
   - Timer-State im Backend speichern (optional)

**Deliverables:**
- Funktionsfähiger Timer mit allen Phasen
- Automatische Phasenwechsel
- UI-Updates in Echtzeit

---

### Phase 3: Event-Erfassung - Basis

**Ziel:** Tore, Assists, Plus/Minus erfassen

**Tasks:**
1. Spieler-Button-Grid (`components/player_buttons.py`):
   - Dynamisches Grid basierend auf Spielern im Spiel
   - Farbcodierung nach Linie
   - Responsive Layout

2. Event-Dialog (`components/event_dialog.py`):
   - dbc.Modal für Event-Auswahl
   - Kategorisierte Event-Buttons
   - Event-Typ-Auswahl

3. Event-Callbacks (`callbacks/event_callbacks.py`):
   - Spieler-Button-Click → Dialog öffnen
   - Event-Auswahl → API-Call
   - Event-Liste aktualisieren

4. API-Integration:
   - POST /api/events für Event-Erfassung
   - GET /api/games/{id}/events für Event-Liste

**Deliverables:**
- Event-Erfassung funktioniert
- Events werden an Backend gesendet
- Event-Liste wird aktualisiert

---

### Phase 4: Erweiterte Events

**Ziel:** Strafen, Bully, Powerplay, Boxplay

**Tasks:**
1. Erweiterte Event-Typen im Dialog
2. Spezial-Events erfassen
3. Validierung (optional)

**Deliverables:**
- Alle Event-Typen erfassbar

---

### Phase 5: Rückgängig & Offline

**Ziel:** Undo-Funktion und Offline-Support

**Tasks:**
1. Undo-Button:
   - Bestätigungsdialog
   - POST /api/games/{id}/events/undo
   - UI-Update

2. SQLite-Lokaldatenbank (`services/local_db.py`):
   - Datenbank-Schema (Player, Game, Event)
   - CRUD-Operationen
   - Pending-Flags

3. Sync-Manager (`services/sync_manager.py`):
   - Push: Lokale Events → Server
   - Pull: Server-Events → Lokal
   - Konflikt-Auflösung
   - Periodischer Sync (alle 5 Sekunden)

4. Offline-Indikator:
   - Status-Anzeige
   - UI-Feedback

**Deliverables:**
- Offline-Modus funktioniert
- Synchronisation bei Verbindung
- Undo-Funktion

---

### Phase 6: Liveticker-Dashboard - Basis

**Ziel:** Spiel-Auswahl und Liveticker-Anzeige

**Tasks:**
1. Dash-App-Setup:
   - Projektstruktur
   - Basis-Layout

2. Spiel-Auswahl:
   - Dropdown mit allen Spielen
   - Filter nach Status

3. Event-Timeline (`components/event_timeline.py`):
   - Chronologische Event-Liste
   - Event-Karten mit Details
   - Auto-Scroll

4. API-Integration:
   - GET /api/games/{id}/events
   - Periodische Updates (dcc.Interval)

**Deliverables:**
- Liveticker zeigt Events
- Auto-Update alle 2 Sekunden

---

### Phase 7: WebSocket-Integration

**Ziel:** Echte Live-Updates ohne Polling

**Tasks:**
1. WebSocket-Client (`services/websocket_client.py`):
   - Verbindung zu Backend WebSocket
   - Nachrichten empfangen
   - Callback-Mechanismus

2. Dash-Integration:
   - WebSocket in Thread
   - State-Updates
   - Dash-Callbacks reagieren

3. Fallback zu Polling:
   - Bei WebSocket-Fehler
   - Automatischer Wechsel

**Deliverables:**
- WebSocket funktioniert
- Live-Updates in Echtzeit
- Fallback zu Polling

---

### Phase 8: Statistik-Grafiken

**Ziel:** Vollständige Statistik-Visualisierung

**Tasks:**
1. Statistik-Berechnung:
   - Nutze Backend-API (GET /api/games/{id}/statistics)
   - Oder Client-seitige Berechnung

2. Plotly-Grafiken (`components/stat_charts.py`):
   - Spieler-Statistiken (Balkendiagramme)
   - Linien-Statistiken
   - Timeline-Grafik
   - Team-Statistiken

3. Callbacks (`callbacks/statistics_callbacks.py`):
   - Statistik-Updates bei neuen Events
   - Grafiken aktualisieren

**Deliverables:**
- Alle Statistik-Grafiken funktionieren
- Auto-Update bei neuen Events

---

### Phase 9: KI-Vorhersagen

**Ziel:** ML-Modell für Spielvorhersagen

**Tasks:**
1. Feature-Engineering (`ml/feature_engineering.py`):
   - Feature-Extraktion aus Events
   - Daten-Aufbereitung

2. ML-Modell (`ml/prediction_model.py`):
   - Modell-Definition (scikit-learn)
   - Training (mit historischen Daten, falls verfügbar)
   - Vorhersage-Pipeline

3. Vorhersage-Anzeige:
   - UI-Komponente
   - Wahrscheinlichkeits-Anzeige
   - Erklärung der Faktoren

4. Callbacks:
   - Vorhersage bei neuen Events
   - Auto-Update

**Deliverables:**
- KI-Vorhersagen funktionieren
- Anzeige im Dashboard
- Erklärung der Vorhersage

---

### Phase 10: PDF-Generator

**Ziel:** Vollständiger Spielbericht als PDF

**Tasks:**
1. PDF-Template:
   - Layout definieren
   - ReportLab-Setup

2. Inhalt-Generierung:
   - Spiel-Info
   - Event-Liste
   - Statistiken
   - KI-Vorhersagen

3. PDF-Download:
   - Button im Dashboard
   - Download-Funktion
   - Optional: Server-seitige Generierung

**Deliverables:**
- PDF-Generator funktioniert
- Download verfügbar
- Vollständiger Inhalt

---

### Phase 11: UI-Polishing

**Ziel:** Benutzerfreundliche Oberflächen

**Tasks:**
1. Farbcodierung konsistent
2. Responsive Design
3. Bestätigungsdialoge
4. Error-Handling
5. Loading-States
6. Tooltips und Hilfen

**Deliverables:**
- Professionelles UI
- Gute UX

---

### Phase 12: Testing & Deployment

**Ziel:** Produktionsreife

**Tasks:**
1. End-to-End-Tests
2. Error-Handling-Tests
3. Performance-Optimierung
4. Deployment-Dokumentation

**Deliverables:**
- Getestete Anwendung
- Deployment-Anleitung

---

## Technische Details

### API-Endpunkte (Backend)

**Spieler:**
- `GET /api/players` - Alle Spieler
- `GET /api/players/{id}` - Einzelner Spieler
- `POST /api/players` - Spieler erstellen

**Spiele:**
- `GET /api/games` - Alle Spiele (optional: `?status=running`)
- `GET /api/games/{id}` - Einzelnes Spiel
- `POST /api/games` - Spiel erstellen
- `PATCH /api/games/{id}/status` - Status ändern
- `GET /api/games/{id}/players` - Spieler eines Spiels

**Events:**
- `POST /api/events` - Event erstellen
- `GET /api/games/{id}/events` - Alle Events eines Spiels
- `POST /api/games/{id}/events/undo` - Letztes Event rückgängig
- `GET /api/games/{id}/statistics` - Statistiken berechnen

**WebSocket:**
- `WS /ws/games/{game_id}` - Live-Updates

**PDF:**
- `GET /api/games/{id}/report` - PDF-Generator (optional)

### Datenmodelle

**Player:**
```python
{
    "id": int,
    "name": str,
    "role": "goalkeeper" | "field_player",
    "created_at": datetime
}
```

**Game:**
```python
{
    "id": int,
    "opponent_name": str,
    "game_date": datetime,
    "status": "setup" | "running" | "paused" | "finished",
    "created_at": datetime,
    "finished_at": datetime | null
}
```

**GamePlayer:**
```python
{
    "id": int,
    "game_id": int,
    "player_id": int,
    "line_number": int | null,  // 1-3 oder null für Torhüter
    "is_active": bool
}
```

**Event:**
```python
{
    "id": int,
    "game_id": int,
    "player_id": int | null,
    "line_number": int | null,
    "event_type": "goal" | "assist" | "plus" | "minus" | "penalty" | 
                  "bully_won" | "bully_lost" | 
                  "powerplay_plus" | "powerplay_minus" |
                  "boxplay_plus" | "boxplay_minus" |
                  "line_plus" | "line_minus",
    "game_time": int,  // Sekunden seit Spielstart
    "timestamp": datetime,
    "is_deleted": bool
}
```

### Dash-Spezifische Patterns

**State-Management:**
```python
# app.py
app.layout = html.Div([
    dcc.Store(id='game-state', data={'game_id': None, 'players': []}),
    dcc.Store(id='timer-state', data={'seconds': 0, 'is_running': False}),
    dcc.Store(id='events-state', data={'events': []}),
    # Layout...
])

# callbacks/timer_callbacks.py
@app.callback(
    Output('timer-display', 'children'),
    Input('interval-component', 'n_intervals'),
    State('timer-state', 'data')
)
def update_timer(n, timer_state):
    if timer_state['is_running']:
        new_seconds = timer_state['seconds'] + 1
        # Update state...
        return format_time(new_seconds)
    return format_time(timer_state['seconds'])
```

**Multi-Page-Navigation:**
```python
# Mit URL-Routing
from dash import dcc, html
import dash_bootstrap_components as dbc

app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    html.Div(id='page-content')
])

@app.callback(
    Output('page-content', 'children'),
    Input('url', 'pathname')
)
def display_page(pathname):
    if pathname == '/setup':
        return game_setup_layout
    elif pathname == '/play':
        return game_play_layout
    elif pathname == '/summary':
        return game_summary_layout
    return game_setup_layout
```

**WebSocket-Integration:**
```python
# services/websocket_client.py
import threading
import websockets
import json

class WebSocketManager:
    def __init__(self, url, callback):
        self.url = url
        self.callback = callback
        self.thread = None
    
    def start(self):
        """Startet WebSocket in separatem Thread"""
        self.thread = threading.Thread(target=self._run)
        self.thread.daemon = True
        self.thread.start()
    
    def _run(self):
        """WebSocket-Loop"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self._connect())
    
    async def _connect(self):
        """WebSocket-Verbindung"""
        async with websockets.connect(self.url) as websocket:
            async for message in websocket:
                data = json.loads(message)
                # Update Dash State via callback
                self.callback(data)
```

### Konfiguration

**Environment-Variablen (`.env`):**

**Spiel-Interface-Dashboard:**
```env
BACKEND_URL=http://localhost:8000
WS_URL=ws://localhost:8000
LOCAL_DB_PATH=./local_game_interface.db
SYNC_INTERVAL=5  # Sekunden
```

**Liveticker-Dashboard:**
```env
BACKEND_URL=http://localhost:8000
WS_URL=ws://localhost:8000
UPDATE_INTERVAL=2  # Sekunden
ML_MODEL_PATH=./ml/model.pkl
```

### Requirements

**dashboard_game_interface/requirements.txt:**
```
dash==2.14.1
dash-bootstrap-components==1.5.0
plotly==5.17.0
pandas==2.1.3
requests==2.31.0
websockets==12.0
python-dotenv==1.0.0
```

**dashboard_liveticker/requirements.txt:**
```
dash==2.14.1
dash-bootstrap-components==1.5.0
plotly==5.17.0
pandas==2.1.3
requests==2.31.0
websockets==12.0
scikit-learn==1.3.2
joblib==1.3.2
reportlab==4.0.7
python-dotenv==1.0.0
```

---

## Erwartete Herausforderungen

1. **WebSocket in Dash:** Dash ist primär synchron - WebSocket benötigt Threading oder asyncio-Integration
2. **State-Management:** Komplexes State über mehrere Seiten hinweg - `dcc.Store` verwenden
3. **Offline-Sync:** Konflikt-Auflösung bei gleichzeitigen Änderungen - Last-Write-Wins
4. **Timer-Genauigkeit:** Browser-basierter Timer kann ungenau sein - Backend-Timer als Option
5. **Performance:** Viele Events können Dashboard verlangsamen - Virtualisierung oder Pagination
6. **Real-time Updates:** Dash ist nicht nativ real-time - WebSocket + Callbacks oder Polling

---

## Erfolgs-Kriterien

✅ Spiel-Interface kann Spiel erstellen und Events erfassen
✅ Timer funktioniert mit automatischen Phasenwechseln
✅ Offline-Modus speichert und synchronisiert korrekt
✅ Liveticker zeigt Live-Updates ohne Reload
✅ Alle Statistik-Grafiken korrekt
✅ KI-Vorhersagen werden angezeigt
✅ PDF-Generator erstellt vollständige Spielberichte
✅ WebSocket-Integration funktioniert
✅ UI ist benutzerfreundlich und responsiv
✅ Alle Funktionen aus ursprünglicher Android-App abgedeckt

---

## Nächste Schritte

1. **Backend sicherstellen:** Backend muss laufen und alle API-Endpunkte bereitstellen
2. **Phase 1 starten:** Spiel-Interface-Dashboard Basis-Setup
3. **Inkrementell entwickeln:** Jede Phase vollständig abschließen vor nächster Phase
4. **Testing:** Nach jeder Phase testen
5. **Iterieren:** Feedback einarbeiten

---

## Support & Dokumentation

Nach Implementierung erstellen:
- `API_DOCS.md` - API-Dokumentation
- `DEPLOYMENT.md` - Deployment-Anleitung
- `TESTING.md` - Test-Szenarien
- `TROUBLESHOOTING.md` - Häufige Probleme

---

**Version:** 1.0  
**Datum:** 2024  
**Projekt:** KIP - Unihockey Statistik-System

