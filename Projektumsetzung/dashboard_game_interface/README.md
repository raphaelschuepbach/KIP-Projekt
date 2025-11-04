# Unihockey Spiel-Interface-Dashboard

Dash-Dashboard für die Datenerfassung während eines Unihockey-Spiels (ersetzt Android-App).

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
# .env bearbeiten und Backend-URL anpassen
```

## Starten

```bash
python app.py
```

Das Dashboard ist dann unter `http://localhost:8501` verfügbar.

## Funktionen

### Spiel-Setup
- Gegnername eingeben
- Spieler auswählen und Linien zuordnen
- Spiel erstellen und starten

### Timer-Management
- Automatische Phasenwechsel:
  - Erste Halbzeit: 0:00 - 20:00
  - Pause: 20:00 - 30:00
  - Zweite Halbzeit: 30:00 - 50:00
  - Verlängerung: > 50:00
- Automatische Pause bei 20:00
- Start/Pause/Weiter-Buttons

### Event-Erfassung
- Tore, Assists, Plus/Minus
- Strafen, Bully, Powerplay, Boxplay
- Linie Plus/Minus
- Spieler-Buttons mit Farbcodierung nach Linie

### Rückgängig-Funktion
- Letztes Event rückgängig machen
- Soft-Delete für Audit-Trail

### Offline-Support (geplant)
- Lokale SQLite-Datenbank
- Automatische Synchronisation bei Verbindung

## Projektstruktur

```
dashboard_game_interface/
├── app.py                    # Haupt-Dash-App
├── config.py                 # Konfiguration
├── layout/                   # Layout-Komponenten
│   ├── game_setup_layout.py
│   ├── game_play_layout.py
│   └── game_summary_layout.py
├── callbacks/                # Dash-Callbacks
│   ├── game_callbacks.py
│   ├── timer_callbacks.py
│   └── event_callbacks.py
├── services/                 # Services
│   └── api_client.py
├── utils/                    # Utilities
│   ├── game_phases.py
│   └── event_types.py
└── requirements.txt
```

## Konfiguration

Die Konfiguration erfolgt über `.env`:
```env
BACKEND_URL=http://localhost:8000
WS_URL=ws://localhost:8000
LOCAL_DB_PATH=./local_game_interface.db
SYNC_INTERVAL=5
```

## Hinweise

- Das Backend muss laufen, bevor das Dashboard gestartet wird
- Für Offline-Modus wird SQLite verwendet (geplant)
- WebSocket-Integration für Live-Updates (geplant)

