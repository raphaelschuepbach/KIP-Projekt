# Unihockey Stats Dashboard

Streamlit Dashboard für die Visualisierung von Unihockey-Statistiken.

## Features

- **Liveticker** - Live-Anzeige der Events
- **Statistiken** - Grafiken und Tabellen für Spieler und Linien
- **Spiele-Verwaltung** - Übersicht aller Spiele
- **Real-time Updates** - WebSocket-Integration (geplant)

## Quick Start

### 1. Requirements installieren
```bash
pip install -r requirements.txt
```

### 2. Backend starten
```bash
# In einem separaten Terminal
python backend/start_backend.py
```

### 3. Dashboard starten
```bash
python start_dashboard.py
```

### 4. Dashboard öffnen
Öffnen Sie http://localhost:8501 in Ihrem Browser

## Seiten

### Dashboard
- Übersicht über alle Spiele und Statistiken
- Backend-Status
- System-Informationen

### Liveticker
- Live-Anzeige der Events
- Aktuelle Statistiken
- WebSocket-Updates (geplant)

### Statistiken
- Spieler-Statistiken (Balkendiagramme)
- Linien-Statistiken
- Event-Timeline
- Rohdaten-Ansicht

### Spiele
- Alle Spiele anzeigen
- Spiel-Details
- Event-Übersicht
- Statistiken pro Spiel

## Konfiguration

Die Backend-URL kann in der `.env` Datei angepasst werden:

```env
BACKEND_URL=http://localhost:8000
WS_URL=ws://localhost:8000
```

## Grafiken

Das Dashboard verwendet Plotly für interaktive Grafiken:

- **Spieler-Statistiken**: Balkendiagramme für Tore, Assists, Plus/Minus
- **Linien-Statistiken**: Balkendiagramme für Plus/Minus pro Linie
- **Event-Timeline**: Scatter-Plot der Events über die Zeit

## WebSocket-Integration

Für echte Live-Updates ist eine WebSocket-Integration geplant:

```python
# Geplant: WebSocket-Verbindung für Live-Updates
async def connect_websocket(game_id):
    uri = f"ws://localhost:8000/ws/games/{game_id}"
    async with websockets.connect(uri) as websocket:
        async for message in websocket:
            data = json.loads(message)
            # Live-Update der UI
```

## Troubleshooting

### Backend nicht erreichbar
- Stellen Sie sicher, dass das Backend läuft: `python backend/start_backend.py`
- Überprüfen Sie die Backend-URL in der `.env` Datei

### Keine Daten angezeigt
- Erstellen Sie zuerst Spiele und Events über das Backend
- Verwenden Sie das Test-Script: `python backend/test_api.py`

### Dashboard lädt nicht
- Überprüfen Sie die Requirements: `pip install -r requirements.txt`
- Starten Sie das Dashboard neu: `python start_dashboard.py`
