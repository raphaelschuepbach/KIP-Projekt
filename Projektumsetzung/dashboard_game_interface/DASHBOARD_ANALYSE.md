# Dashboard-Analyse: Spiel-Interface

Diese Dokumentation beschreibt detailliert den Aufbau und die Funktionsweise des Spiel-Interface-Dashboards.

---

## 📋 Übersicht

Das Spiel-Interface-Dashboard ist für die **Datenerfassung während des Spiels** zuständig.

**Port**: `8501`  
**Framework**: Dash (Plotly)  
**UI**: Bootstrap Components

---

## 🏗️ Architektur

### Komponenten-Struktur

```
dashboard_game_interface/
├── app.py                    # Haupt-Dash-App
├── layout/                   # Layout-Komponenten
├── callbacks/                # Dash-Callbacks
├── services/                 # API/WebSocket Clients
├── components/               # Wiederverwendbare Komponenten
├── utils/                    # Hilfsfunktionen
└── local_game_interface.db   # Lokale DB (Offline-Modus)
```

---

## 🔧 Hauptkomponenten im Detail

### 1. Dash-App (`app.py`)

#### Initialisierung
```python
app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css"
    ],
    suppress_callback_exceptions=True
)
```

#### Layout-Struktur
- **Global Stores**: Daten, die über alle Seiten hinweg verfügbar sind
- **Navigation**: Navbar mit Links zu verschiedenen Seiten
- **Page Content**: Dynamischer Inhalt basierend auf URL
- **Validation Layout**: Alle möglichen Komponenten für Callback-Validierung

#### Global Stores
- `game-state-store`: Aktuelles Spiel (game_id, players)
- `global-timer-store`: Timer-Status (seconds, is_running, phase)
- `players-store`: Alle verfügbaren Spieler
- `selected-players-store`: Ausgewählte Spieler für Spiel
- `game-id-store`: Aktuelle Spiel-ID
- `events-store`: Events des aktuellen Spiels
- `timer-state-store`: Timer-Status
- Button-Click-Stores: Für Callback-Validierung (umgeht "nonexistent object" Fehler)

#### Navigation
- **Multi-Page-App**: Verschiedene Seiten (`/`, `/setup`, `/play`, `/summary`)
- **URL-basierte Navigation**: `dcc.Location` Komponente

---

### 2. Layouts (`layout/`)

#### 2.1 Home Layout (`home_layout.py`)
- **Startseite** mit Übersicht
- Spiel-Auswahl
- Navigation zu anderen Seiten

#### 2.2 Game Setup Layout (`game_setup_layout.py`)
- **Spiel-Erstellung**:
  - Gegner-Name Input
  - Spiel-Datum Input
  - Spieler-Auswahl für Linie 1, 2, 3
  - Torhüter-Auswahl
- **Spieler-Dropdowns**: Dynamisch aus `players-store` geladen
- **Validierung**: Button nur aktiv, wenn alle Felder ausgefüllt

#### 2.3 Game Play Layout (`game_play_layout.py`)
- **Haupt-Spiel-Interface**:
  - Timer-Anzeige (mit Phasen: FIRST_HALF, SECOND_HALF, etc.)
  - Spielstand-Anzeige
  - Linien-Buttons (Plus/Minus pro Linie)
  - Spieler-Buttons (Tore, Assists, Strafen)
  - Event-Liste (chronologisch)
  - Steuerungs-Buttons (Start, Pause, Beenden, Undo)
- **Offline-Indikator**: Zeigt Verbindungsstatus

#### 2.4 Game Summary Layout (`game_summary_layout.py`)
- **Spiel-Zusammenfassung** nach Spielende
- Statistiken-Anzeige
- Navigation zurück zum Hauptmenü

---

### 3. Callbacks (`callbacks/`)

#### 3.1 Game Callbacks (`game_callbacks.py`)

**Funktionen**:
- `load_players()`: Lädt alle Spieler vom Backend
- `update_start_button_state_store()`: Aktualisiert Button-Status (disabled/enabled)
- `map_button_state_to_button()`: Mappt Store auf Button (Clientside)
- `create_game()`: Erstellt neues Spiel
- `load_last_game_assignments()`: Lädt letzte Spieler-Zuordnungen

**Besonderheiten**:
- Verwendet **Clientside-Callbacks** für Input-Felder (umgeht Validierungsfehler)
- Speichert Input-Werte in Stores (`opponent-name-store`, `game-date-store`)
- Button-Status wird in Store gespeichert, nicht direkt am Button

#### 3.2 Event Callbacks (`event_callbacks.py`)

**Funktionen**:
- `create_event()`: Erstellt neues Event
- `undo_event()`: Macht letztes Event rückgängig
- `update_event_list()`: Aktualisiert Event-Liste

**Besonderheiten**:
- Verwendet **Clientside-Callback** für `undo-button` (umgeht Validierungsfehler)
- `undo-button-clicks-store` speichert Button-Clicks
- `undo-button-disabled-store` speichert disabled-Status

#### 3.3 Navigation Callbacks (`navigation_callbacks.py`)

**Funktionen**:
- `handle_game_buttons()`: Steuert Spiel-Status (Start, Pause, Beenden)
- `handle_opponent_goal()`: Erstellt Gegner-Tor
- `update_game_display()`: Aktualisiert Spiel-Anzeige
- `toggle_components()`: Zeigt/versteckt Komponenten basierend auf Seite

**Besonderheiten**:
- Verwendet **Clientside-Callbacks** für alle Buttons
- Button-Clicks werden in Stores gespeichert
- `pathname`-Checks in allen Callbacks (nur auf `/play` Seite aktiv)

#### 3.4 Player Callbacks (`player_callbacks.py`)

**Funktionen**:
- `handle_player_button_click()`: Verarbeitet Spieler-Button-Clicks
- `show_event_dialog()`: Zeigt Event-Dialog (für Assists, Strafen)
- `confirm_event()`: Bestätigt Event-Erstellung

#### 3.5 Timer Callbacks (`timer_callbacks.py`)

**Funktionen**:
- `update_timer()`: Aktualisiert Timer-Anzeige
- `create_timer_display()`: Erstellt Timer-UI-Komponente

**Timer-Phasen**:
- `FIRST_HALF`: Erste Halbzeit (0-20 Minuten)
- `HALFTIME`: Halbzeitpause
- `SECOND_HALF`: Zweite Halbzeit (20-40 Minuten)
- `FINISHED`: Spiel beendet

#### 3.6 Offline Callbacks (`offline_callbacks.py`)

**Funktionen**:
- `check_connection()`: Prüft Backend-Verbindung
- `sync_offline_events()`: Synchronisiert lokale Events
- `update_offline_indicator()`: Aktualisiert Offline-Anzeige

---

### 4. Services (`services/`)

#### 4.1 API Client (`api_client.py`)

**Zweck**: REST API Kommunikation mit Backend

**Methoden**:
- `get_players()`: Lädt alle Spieler
- `get_games()`: Lädt alle Spiele
- `get_game(game_id)`: Lädt einzelnes Spiel
- `create_game()`: Erstellt neues Spiel
- `update_game_status()`: Aktualisiert Spiel-Status
- `create_event()`: Erstellt Event
- `get_game_events()`: Lädt Events eines Spiels
- `delete_event()`: Löscht Event (Undo)
- `get_statistics()`: Lädt Statistiken

**Fehlerbehandlung**:
- Try-Except-Blocks für alle Requests
- Detaillierte Fehlermeldungen
- Fallback auf lokale DB bei Fehler

#### 4.2 WebSocket Client (`websocket_client.py`)

**Zweck**: Empfängt Live-Updates vom Backend

**Funktionsweise**:
1. Verbindet sich mit `WS /ws/games/{game_id}`
2. Läuft in separatem Thread (asyncio)
3. Empfängt JSON-Nachrichten
4. Ruft Callback-Funktion auf

**Methoden**:
- `connect()`: Startet Verbindung
- `disconnect()`: Trennt Verbindung
- `_connect()`: Asyncio-Verbindungslogik
- `_ping_loop()`: Sendet Ping-Nachrichten (alle 30 Sekunden)

**Nachrichten-Typen**:
- `event_created`: Neues Event wurde erstellt
- `event_deleted`: Event wurde gelöscht
- `game_status_changed`: Spiel-Status hat sich geändert

#### 4.3 Local DB (`local_db.py`)

**Zweck**: SQLite-Datenbank für Offline-Modus

**Tabellen**:
- `players`: Lokale Spieler-Kopie
- `games`: Lokale Spiele
- `game_players`: Spieler-Zuordnungen
- `events`: Lokale Events

**Funktionen**:
- `insert_event()`: Speichert Event lokal
- `get_pending_events()`: Lädt nicht-synchronisierte Events
- `mark_event_synced()`: Markiert Event als synchronisiert
- `mark_event_deleted()`: Markiert Event als gelöscht

**Verwendung**: Wird verwendet, wenn Backend nicht erreichbar ist

#### 4.4 Sync Manager (`sync_manager.py`)

**Zweck**: Synchronisiert lokale Events mit Backend

**Funktionsweise**:
1. Prüft Backend-Verbindung
2. **Push**: Sendet lokale Events → Server
3. **Pull**: Holt neue Events vom Server
4. Läuft periodisch (konfigurierbar)

**Methoden**:
- `start()`: Startet periodische Synchronisation
- `stop()`: Stoppt Synchronisation
- `sync_all()`: Synchronisiert alle pending Änderungen
- `sync_pending_events()`: Sendet lokale Events
- `sync_game_events()`: Holt Events vom Server

**Threading**: Läuft in separatem Thread (daemon)

#### 4.5 WebSocket Sender (`websocket_sender.py`)

**Zweck**: Sendet Nachrichten über WebSocket (optional)

**Verwendung**: Primär wird REST API verwendet, WebSocket-Sender ist optional

---

### 5. Components (`components/`)

#### 5.1 Player Buttons (`player_buttons.py`)
- **Wiederverwendbare Komponente** für Spieler-Buttons
- Zeigt Spieler-Name und Avatar
- Click-Handler für Event-Erstellung

#### 5.2 Line Buttons (`line_buttons.py`)
- **Linien-Buttons** für Plus/Minus
- Pro Linie (1, 2, 3) zwei Buttons (Plus, Minus)
- Erstellt `LINE_PLUS`/`LINE_MINUS` Events

#### 5.3 Offline Indicator (`offline_indicator.py`)
- **Anzeige** für Verbindungsstatus
- Grün: Online
- Rot: Offline

---

### 6. Utils (`utils/`)

#### 6.1 Event Types (`event_types.py`)
- **Event-Typ-Definitionen**: "goal", "assist", "penalty", etc.
- Display-Namen für Events
- Farben für Event-Typen

#### 6.2 Game Phases (`game_phases.py`)
- **Spiel-Phasen**: FIRST_HALF, HALFTIME, SECOND_HALF, FINISHED
- Phasen-Logik und Übergänge

---

## 🔄 Datenfluss

### Spiel-Erstellung

```
1. Benutzer füllt Formular aus
   ↓
2. Clientside-Callback speichert Werte in Stores
   ↓
3. Python-Callback erstellt Spiel via API
   ↓
4. Backend erstellt Spiel in DB
   ↓
5. Dashboard navigiert zu /play
```

### Event-Erstellung

```
1. Benutzer klickt auf Spieler-Button
   ↓
2. Event-Dialog wird angezeigt (falls nötig)
   ↓
3. Event wird via API erstellt
   ↓
4. Backend speichert Event und sendet WebSocket-Broadcast
   ↓
5. WebSocket-Client empfängt Update
   ↓
6. Event-Liste wird aktualisiert
```

### Offline-Modus

```
1. Backend nicht erreichbar
   ↓
2. Event wird in lokale DB gespeichert
   ↓
3. Sync Manager versucht periodisch zu synchronisieren
   ↓
4. Bei erfolgreicher Verbindung: Events werden gesendet
   ↓
5. Events werden als synchronisiert markiert
```

---

## 🎯 Besonderheiten

### Callback-Validierung

**Problem**: Dash validiert Callbacks vor Ausführung, auch wenn Komponenten nicht im aktuellen Layout sind.

**Lösung**:
- **Clientside-Callbacks** für Input-Felder und Buttons
- **Stores** für Button-Clicks und States
- **Pathname-Checks** in allen Callbacks
- **Validation Layout** enthält alle möglichen Komponenten

### Offline-Funktionalität

- **Lokale DB**: Speichert Events, wenn Backend nicht erreichbar
- **Sync Manager**: Synchronisiert automatisch bei Verbindung
- **Transparent**: Benutzer merkt keinen Unterschied

---

## ✅ Zusammenfassung

Das Spiel-Interface-Dashboard ist **vollständig funktionsfähig** und bietet:
- ✅ Multi-Page-Navigation
- ✅ Spiel-Erstellung mit Spieler-Auswahl
- ✅ Event-Erstellung während des Spiels
- ✅ Timer mit Phasen-Management
- ✅ Offline-Modus mit lokaler DB
- ✅ WebSocket für Live-Updates
- ✅ Robuste Callback-Validierung

