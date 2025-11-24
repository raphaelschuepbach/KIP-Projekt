# Dashboard-Analyse: Liveticker

Diese Dokumentation beschreibt detailliert den Aufbau und die Funktionsweise des Liveticker-Dashboards.

---

## 📋 Übersicht

Das Liveticker-Dashboard ist für **Live-Anzeige, Statistiken, KI-Vorhersagen und Spielberichte** zuständig.

**Port**: `8502`  
**Framework**: Dash (Plotly)  
**UI**: Bootstrap Components

---

## 🏗️ Architektur

### Komponenten-Struktur

```
dashboard_liveticker/
├── app.py                    # Haupt-Dash-App
├── layout/                   # Layout-Komponenten
├── callbacks/                # Dash-Callbacks
├── services/                 # API/WebSocket/ChatGPT/PDF
├── ml/                       # Machine Learning
└── utils/                    # Hilfsfunktionen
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
- **Intervals**: Für periodische Updates

#### Global Stores
- `game-state-store`: Aktuelles Spiel (game_id)
- `events-store`: Events des aktuellen Spiels
- `statistics-store`: Berechnete Statistiken
- `websocket-state-store`: WebSocket-Verbindungsstatus
- `liveticker-game-id-store`: Aktuelle Spiel-ID für Liveticker
- `liveticker-timer-store`: Timer-Status
- `liveticker-score-store`: Spielstand
- `liveticker-events-store`: Events für Timeline

#### Navigation
- **Multi-Page-App**: Verschiedene Seiten (`/`, `/liveticker`, `/statistics`, `/report`)
- **URL-basierte Navigation**: `dcc.Location` Komponente

---

### 2. Layouts (`layout/`)

#### 2.1 Home Layout (`home_layout.py`)
- **Startseite** mit Spiel-Auswahl
- Dropdown für verfügbare Spiele
- Navigation zu anderen Seiten

#### 2.2 Liveticker Layout (`liveticker_layout.py`)
- **Live-Event-Timeline**: Vertikale Timeline mit Events
- **Timer und Spielstand**: Aktuelle Spielzeit und Score
- **KI-Vorhersagen**: Siegwahrscheinlichkeit, nächstes Event, Linien-Performance
- **Live-Updates**: Automatische Aktualisierung via WebSocket

#### 2.3 Statistics Layout (`statistics_layout.py`)
- **Spieler-Statistiken**: Tore, Assists, Plus/Minus pro Spieler
- **Team-Statistiken**: Gesamt-Statistiken
- **Linien-Statistiken**: Plus/Minus pro Linie
- **Charts**: Plotly-Grafiken für Visualisierung

#### 2.4 Game Report Layout (`game_report_layout.py`)
- **Spielbericht**: Narrative Zusammenfassung
- **Statistiken**: Detaillierte Statistiken
- **PDF-Download**: Button zum Herunterladen des Berichts

#### 2.5 Predictions Layout (`predictions_layout.py`)
- **KI-Vorhersagen**: Detaillierte Vorhersagen
- **Konfidenz**: Konfidenz-Werte für Vorhersagen

---

### 3. Callbacks (`callbacks/`)

#### 3.1 Liveticker Callbacks (`liveticker_callbacks.py`)

**Funktionen**:
- `toggle_liveticker_components()`: Zeigt/versteckt Komponenten
- `update_live_game_status()`: Aktualisiert Spiel-Status
- `update_timer_score()`: Aktualisiert Timer und Spielstand
- `update_liveticker_timeline()`: Aktualisiert Event-Timeline
- `update_predictions()`: Aktualisiert KI-Vorhersagen

**Besonderheiten**:
- Automatische Updates alle 2 Sekunden (via `update-interval`)
- WebSocket-Updates für Echtzeit-Aktualisierung
- Timeline zeigt nur Tore und Strafen (keine Assists separat)

#### 3.2 Statistics Callbacks (`statistics_callbacks.py`)

**Funktionen**:
- `update_statistics()`: Berechnet und aktualisiert Statistiken
- `update_player_statistics_chart()`: Aktualisiert Spieler-Statistiken-Chart
- `update_line_statistics_chart()`: Aktualisiert Linien-Statistiken-Chart

**Charts**:
- **Bar Charts**: Für Spieler-Statistiken
- **Line Charts**: Für Linien-Performance über Zeit

#### 3.3 Predictions Callbacks (`predictions_callbacks.py`)

**Funktionen**:
- `update_predictions()`: Aktualisiert KI-Vorhersagen
- `display_win_probability()`: Zeigt Siegwahrscheinlichkeit
- `display_next_event()`: Zeigt nächstes Event
- `display_line_performance()`: Zeigt Linien-Performance

**Vorhersagen**:
- Siegwahrscheinlichkeit (0-100%)
- Nächstes Event (Typ und Spieler)
- Linien-Performance (Plus/Minus am Anfang)

#### 3.4 Report Callbacks (`report_callbacks.py`)

**Funktionen**:
- `generate_report()`: Generiert Spielbericht
- `download_pdf()`: Erstellt und lädt PDF herunter

**Prozess**:
1. Lädt Spiel-Daten
2. Generiert narrative Zusammenfassung (ChatGPT oder Standard)
3. Erstellt PDF
4. Bietet Download an

#### 3.5 WebSocket Callbacks (`websocket_callbacks.py`)

**Funktionen**:
- `connect_websocket()`: Verbindet WebSocket
- `handle_websocket_message()`: Verarbeitet WebSocket-Nachrichten
- `update_from_websocket()`: Aktualisiert UI basierend auf Nachrichten

**Nachrichten-Typen**:
- `event_created`: Neues Event → Aktualisiert Timeline
- `event_deleted`: Event gelöscht → Aktualisiert Timeline
- `game_status_changed`: Status geändert → Aktualisiert Anzeige

---

### 4. Services (`services/`)

#### 4.1 API Client (`api_client.py`)

**Zweck**: REST API Kommunikation mit Backend

**Methoden**:
- `get_games()`: Lädt alle Spiele
- `get_game(game_id)`: Lädt einzelnes Spiel
- `get_game_events()`: Lädt Events eines Spiels
- `get_statistics()`: Lädt Statistiken

**Identisch** zum Game-Interface API Client

#### 4.2 WebSocket Client (`websocket_client.py`)

**Zweck**: Empfängt Live-Updates vom Backend

**Funktionsweise**:
1. Verbindet sich mit `WS /ws/games/{game_id}`
2. Läuft in separatem Thread (asyncio)
3. Empfängt JSON-Nachrichten
4. Speichert in `message_queue`
5. Ruft Callback-Funktion auf

**Besonderheiten**:
- **Message Queue**: Speichert Nachrichten für Dash-Thread
- `get_pending_messages()`: Gibt pending Nachrichten zurück

#### 4.3 ChatGPT Generator (`chatgpt_generator.py`)

**Zweck**: Generiert narrative Spielzusammenfassungen

**Funktionsweise**:
1. Prüft, ob OpenAI API verfügbar ist
2. Erstellt Prompt aus Spiel-Daten
3. Ruft ChatGPT API auf
4. Gibt generierten Text zurück

**Fallback**: Standard-Zusammenfassung, wenn API nicht verfügbar

**Konfiguration**:
- `OPENAI_API_KEY`: API-Key in `.env`
- `OPENAI_MODEL`: Modell (Standard: `gpt-3.5-turbo`)

#### 4.4 PDF Generator (`pdf_generator.py`)

**Zweck**: Generiert PDF-Spielberichte

**Bibliothek**: ReportLab

**Inhalt**:
- Spiel-Informationen
- Narrative Zusammenfassung
- Statistiken
- Spieler-Statistiken
- KI-Vorhersagen
- Event-Chronologie

**Funktionsweise**:
1. Erstellt PDF-Buffer
2. Fügt Inhalte hinzu (Titel, Text, Tabellen)
3. Generiert PDF
4. Gibt Bytes zurück

---

### 5. Machine Learning (`ml/`)

Siehe `MODELL_ANALYSE.md` für detaillierte Dokumentation.

**Kurze Übersicht**:
- **4 ML-Modelle**: Siegwahrscheinlichkeit, Events, Spieler, Linien
- **Online Learning**: Lernt kontinuierlich aus neuen Spielen
- **Feature Engineering**: Extrahiert Features aus Spiel-Daten

---

## 🔄 Datenfluss

### Live-Update

```
1. Event wird im Game-Interface erstellt
   ↓
2. Backend sendet WebSocket-Broadcast
   ↓
3. WebSocket-Client empfängt Nachricht
   ↓
4. Callback aktualisiert UI
   ↓
5. Timeline wird aktualisiert
   ↓
6. Statistiken werden neu berechnet
   ↓
7. KI-Vorhersagen werden aktualisiert
```

### Statistiken-Berechnung

```
1. Callback lädt Events vom Backend
   ↓
2. Events werden verarbeitet
   ↓
3. Statistiken werden berechnet
   ↓
4. Charts werden aktualisiert
```

### PDF-Generierung

```
1. Benutzer klickt auf "PDF herunterladen"
   ↓
2. Spiel-Daten werden geladen
   ↓
3. ChatGPT generiert Zusammenfassung (optional)
   ↓
4. PDF wird generiert
   ↓
5. PDF wird zum Download angeboten
```

---

## 🎯 Besonderheiten

### Echtzeit-Updates
- **WebSocket**: Für sofortige Updates
- **Polling**: Alle 2 Sekunden als Fallback
- **Kombiniert**: Beide Methoden für Zuverlässigkeit

### KI-Vorhersagen
- **Automatisch**: Werden bei jedem Update neu berechnet
- **Bedingt**: Nur wenn genug Daten vorhanden (mindestens 3 Spiele)
- **Konfidenz**: Zeigt Konfidenz-Werte an

### PDF-Generierung
- **On-Demand**: Wird nur bei Bedarf generiert
- **ChatGPT**: Optional für variierende Zusammenfassungen
- **Vollständig**: Enthält alle relevanten Informationen

---

## ✅ Zusammenfassung

Das Liveticker-Dashboard ist **vollständig funktionsfähig** und bietet:
- ✅ Live-Event-Timeline
- ✅ Echtzeit-Updates via WebSocket
- ✅ Detaillierte Statistiken mit Charts
- ✅ KI-Vorhersagen
- ✅ Spielberichte mit PDF-Export
- ✅ ChatGPT-Integration (optional)

