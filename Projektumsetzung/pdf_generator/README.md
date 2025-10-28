# Unihockey PDF-Generator

Generiert professionelle Spielberichte als PDF-Dokumente.

## Features

- **Zwei PDF-Engines**: ReportLab und WeasyPrint
- **Vollständige Spielberichte** mit Statistiken und Events
- **KI-Erkenntnisse** in PDF-Format
- **Professionelles Layout** mit Tabellen und Grafiken
- **Batch-Generierung** für alle Spiele

## PDF-Engines

### ReportLab
- **Vorteile**: Schnell, zuverlässig, gute Tabellen-Unterstützung
- **Nachteile**: Begrenzte HTML/CSS-Unterstützung
- **Verwendung**: Für strukturierte Berichte mit vielen Tabellen

### WeasyPrint
- **Vorteile**: Vollständige HTML/CSS-Unterstützung, moderne Layouts
- **Nachteile**: Langsamer, mehr Dependencies
- **Verwendung**: Für moderne, visuell ansprechende Berichte

## Quick Start

### 1. Requirements installieren
```bash
pip install -r requirements.txt
```

### 2. Einzelnen Bericht generieren
```bash
# Mit ReportLab (Standard)
python generate_report.py <game_id>

# Mit WeasyPrint
python generate_report.py <game_id> --engine weasyprint

# Mit benutzerdefiniertem Dateinamen
python generate_report.py <game_id> --output mein_bericht.pdf
```

### 3. Alle Spiele generieren
```bash
python batch_generate.py
```

## Verwendung

### Einzelner Bericht
```bash
# Spiel 1 mit ReportLab
python generate_report.py 1

# Spiel 1 mit WeasyPrint
python generate_report.py 1 --engine weasyprint

# Mit Backend-URL
python generate_report.py 1 --backend-url http://localhost:8000
```

### Batch-Generierung
```bash
# Generiert PDFs für alle Spiele
python batch_generate.py
```

## Bericht-Inhalte

### Spiel-Informationen
- Gegner, Datum, Status
- Spieldauer, Spiel-ID
- Grundlegende Statistiken

### Events nach Perioden
- **1. Drittel** (0-10 Minuten)
- **2. Drittel** (10-20 Minuten)
- **3. Drittel** (20+ Minuten)
- Event-Details mit Zeitstempel

### Detaillierte Statistiken
- **Spieler-Statistiken**: Tore, Assists, Plus/Minus, Bully, PP, BP
- **Linien-Statistiken**: Plus/Minus pro Linie
- **Event-Statistiken**: Häufigkeit verschiedener Event-Typen

### Top-Performer
- 🥇 Top-Scorer
- 🎯 Top-Assist-Geber
- 📈 Bestes Plus/Minus

### KI-Erkenntnisse
- Automatische Analyse der Spiel-Daten
- Performance-Insights
- Zeit-basierte Erkenntnisse

## Konfiguration

### Umgebungsvariablen (.env)
```env
BACKEND_URL=http://localhost:8000
OUTPUT_DIR=reports/
TEMPLATE_DIR=templates/
```

### PDF-Einstellungen
```python
PDF_SETTINGS = {
    'page_width': 210,  # A4 width in mm
    'page_height': 297,  # A4 height in mm
    'margin': 20,  # Margin in mm
    'font_size': 10,
    'title_font_size': 16,
    'header_font_size': 12
}
```

## Bericht-Layout

### ReportLab-Layout
- **Strukturierte Tabellen** für Statistiken
- **Einfache Formatierung** mit ReportLab-Styles
- **Kompakte Darstellung** für viele Daten

### WeasyPrint-Layout
- **Moderne CSS-Styles** mit Farben und Icons
- **Responsive Design** für verschiedene Bildschirmgrößen
- **Visuell ansprechende** Event-Darstellung

## Event-Typen

### Farbkodierung (WeasyPrint)
- **Tore**: Grün (#10b981)
- **Assists**: Blau (#3b82f6)
- **Plus**: Hellgrün (#84cc16)
- **Minus**: Orange (#f59e0b)
- **Strafen**: Rot (#ef4444)
- **Bully gewonnen**: Lila (#8b5cf6)
- **Bully verloren**: Grau (#6b7280)

### Icons
- ⚽ Tore
- 🎯 Assists
- ➕ Plus
- ➖ Minus
- ⚠️ Strafen
- ✅ Bully gewonnen
- ❌ Bully verloren
- ⚡ Powerplay
- 🛡️ Boxplay

## Ausgabe-Verzeichnisse

```
reports/
├── reportlab/          # ReportLab PDFs
│   ├── spielbericht_1_20240115_143022.pdf
│   └── spielbericht_2_20240115_143025.pdf
└── weasyprint/         # WeasyPrint PDFs
    ├── spielbericht_1_20240115_143022.pdf
    └── spielbericht_2_20240115_143025.pdf
```

## Troubleshooting

### WeasyPrint-Fehler
```bash
# Ubuntu/Debian
sudo apt-get install python3-dev python3-pip python3-cffi python3-brotli libpango-1.0-0 libharfbuzz0b libpangoft2-1.0-0

# macOS
brew install pango

# Windows
# WeasyPrint sollte mit pip install funktionieren
```

### ReportLab-Fehler
```bash
# Falls Font-Probleme auftreten
pip install --upgrade reportlab
```

### Backend-Verbindung
- Stellen Sie sicher, dass das Backend läuft
- Überprüfen Sie die Backend-URL
- Testen Sie die API-Verbindung

## Erweiterte Features

### Benutzerdefinierte Templates
- HTML-Templates für WeasyPrint
- ReportLab-Styles anpassen
- Logo und Branding hinzufügen

### Batch-Processing
- Automatische Generierung aller Spiele
- Parallel-Processing für große Datenmengen
- E-Mail-Versand (geplant)

### Cloud-Integration
- Upload zu Cloud-Speicher
- Automatische Archivierung
- Download-Links generieren
