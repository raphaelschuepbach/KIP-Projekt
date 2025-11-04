# Unihockey Liveticker-Dashboard

Dash-Dashboard für Live-Anzeige, Statistiken, KI-Vorhersagen und Spielzusammenfassungen.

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

Das Dashboard ist dann unter `http://localhost:8502` verfügbar.

## Funktionen

### Liveticker
- Live-Anzeige der Events
- Auto-Update alle 2 Sekunden
- Chronologische Event-Timeline
- Schnelle Statistiken

### Statistiken
- Spieler-Statistiken (Tore, Assists, Plus/Minus)
- Linien-Statistiken
- Team-Statistiken
- Interaktive Plotly-Grafiken

### KI-Vorhersagen (geplant)
- Siegwahrscheinlichkeit
- Vorhersage nächstes Tor
- Spieler-Performance-Vorhersagen

### Spielbericht (geplant)
- PDF-Generator
- Vollständige Spielzusammenfassung
- Statistiken und Grafiken
- KI-Vorhersage-Ergebnisse

## Projektstruktur

```
dashboard_liveticker/
├── app.py                    # Haupt-Dash-App
├── config.py                 # Konfiguration
├── layout/                   # Layout-Komponenten
│   ├── liveticker_layout.py
│   ├── statistics_layout.py
│   ├── predictions_layout.py
│   └── game_report_layout.py
├── callbacks/                # Dash-Callbacks
│   ├── liveticker_callbacks.py
│   └── statistics_callbacks.py
├── services/                 # Services
│   └── api_client.py
├── ml/                       # ML-Module (geplant)
│   ├── feature_engineering.py
│   ├── prediction_model.py
│   └── model_training.py
└── requirements.txt
```

## Konfiguration

Die Konfiguration erfolgt über `.env`:
```env
BACKEND_URL=http://localhost:8000
WS_URL=ws://localhost:8000
UPDATE_INTERVAL=2
ML_MODEL_PATH=./ml/model.pkl
```

## Hinweise

- Das Backend muss laufen, bevor das Dashboard gestartet wird
- WebSocket-Integration für Live-Updates (geplant)
- ML-Modell muss trainiert werden für KI-Vorhersagen

