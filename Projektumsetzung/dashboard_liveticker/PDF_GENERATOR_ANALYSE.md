# PDF Generator Analyse: Spielberichte

Diese Dokumentation beschreibt den PDF-Generator für Spielberichte.

---

## 📋 Übersicht

Der **PDF Generator** erstellt professionelle PDF-Spielberichte mit allen relevanten Informationen.

**Bibliothek**: ReportLab  
**Format**: A4  
**Verwendung**: Nur im Liveticker-Dashboard

---

## 🔧 Funktionsweise

### Initialisierung

```python
class PDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_styles()
```

**Styles**:
- `title_style`: Für Titel (24pt, zentriert, blau)
- `heading_style`: Für Überschriften (16pt, grau)

---

## 📄 PDF-Struktur

### 1. Titel
- **Text**: "Spielbericht"
- **Style**: `title_style`
- **Position**: Oben, zentriert

### 2. Spiel-Informationen
- **Tabelle** mit:
  - Gegner
  - Datum
  - Status
- **Format**: 2 Spalten (Label | Wert)

### 3. Spielzusammenfassung
- **Narrativer Text**: Von ChatGPT oder Standard
- **Format**: Mehrere Absätze
- **Style**: Normal, 11pt, 16pt Zeilenabstand

### 4. Statistiken
- **Tabelle** mit:
  - Tore
  - Assists
  - Plus/Minus
- **Format**: 2 Spalten

### 5. Spieler-Statistiken
- **Tabelle** mit:
  - Spieler-ID
  - Tore
  - Assists
  - Plus/Minus
- **Format**: 4 Spalten
- **Sortierung**: Nach Spieler-ID

### 6. KI-Vorhersagen
- **Tabelle** mit:
  - Siegwahrscheinlichkeit
  - Konfidenz
- **Format**: 2 Spalten

### 7. Event-Chronologie
- **Tabelle** mit:
  - Zeit (MM:SS)
  - Event-Typ
  - Spieler-ID
  - Linie
- **Format**: 4 Spalten
- **Limit**: Erste 50 Events
- **Formatierung**: Zebra-Streifen (abwechselnd weiß/grau)

---

## 🎨 Styling

### Tabellen-Styles

```python
TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),  # Header grau
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),  # Header weiß
    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),  # Zentriert
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),  # Header fett
    ('FONTSIZE', (0, 0), (-1, -1), 10),  # 10pt Schrift
    ('BOTTOMPADDING', (0, 0), (-1, -1), 12),  # Padding
    ('GRID', (0, 0), (-1, -1), 1, colors.black)  # Rahmen
])
```

### Farben
- **Titel**: Blau (`#1f77b4`)
- **Überschriften**: Grau (`#2c3e50`)
- **Header**: Grau (`colors.grey`)
- **Zellen**: Beige (`colors.beige`)
- **Zebra**: Weiß/Grau (`colors.white`, `colors.lightgrey`)

---

## 📊 Daten-Verarbeitung

### Spiel-Informationen

```python
game_info = [
    ["Gegner:", game.get("opponent_name", "Unbekannt")],
    ["Datum:", game.get("game_date", "Unbekannt")],
    ["Status:", game.get("status", "Unbekannt")],
]
```

### Statistiken

```python
total_goals = sum(statistics.get("player_goals", {}).values())
total_assists = sum(statistics.get("player_assists", {}).values())
total_plus = sum(statistics.get("line_plus_minus", {}).values())
```

### Spieler-Statistiken

```python
all_player_ids = set()
all_player_ids.update(statistics.get("player_goals", {}).keys())
all_player_ids.update(statistics.get("player_assists", {}).keys())
all_player_ids.update(statistics.get("player_plus_minus", {}).keys())

for player_id in sorted(all_player_ids):
    goals = statistics.get("player_goals", {}).get(player_id, 0)
    assists = statistics.get("player_assists", {}).get(player_id, 0)
    plus_minus = statistics.get("player_plus_minus", {}).get(player_id, 0)
```

### Event-Chronologie

```python
for event in events[:50]:  # Erste 50 Events
    if event.get("is_deleted", False):
        continue
    
    game_time = event.get("game_time", 0)
    minutes = game_time // 60
    seconds = game_time % 60
    time_str = f"{minutes:02d}:{seconds:02d}"
```

---

## 🔄 Generierungs-Prozess

### `generate_game_report()`

**Prozess**:
1. Erstellt BytesIO-Buffer
2. Erstellt SimpleDocTemplate (A4)
3. Erstellt Story-Liste
4. Fügt Inhalte hinzu:
   - Titel
   - Spiel-Info
   - Zusammenfassung
   - Statistiken
   - Spieler-Statistiken
   - KI-Vorhersagen
   - Event-Chronologie
5. Generiert PDF
6. Gibt Bytes zurück

**Rückgabe**: `bytes` (für Download)

---

## 📥 Download

### Im Report Callback

```python
@app.callback(
    Output("pdf-download-trigger", "data"),
    Input("download-pdf-button", "n_clicks")
)
def download_pdf(n_clicks):
    if n_clicks:
        pdf_bytes = pdf_generator.generate_game_report(
            game=game,
            events=events,
            statistics=statistics,
            predictions=predictions,
            narrative_text=narrative
        )
        # PDF wird zum Download angeboten
        return send_bytes(pdf_bytes, filename="spielbericht.pdf")
```

---

## 🎯 Besonderheiten

### Text-Formatierung
- **Absätze**: Werden bei doppelten Zeilenumbrüchen getrennt
- **Einzelne Zeilenumbrüche**: Werden durch Leerzeichen ersetzt
- **Whitespace**: Wird entfernt

### Tabellen-Layout
- **Spaltenbreiten**: Konfigurierbar (z.B. 4cm, 10cm)
- **Zebra-Streifen**: Für bessere Lesbarkeit
- **Rahmen**: Schwarze Linien

### Seiten-Layout
- **A4**: Standard-Seitengröße
- **Margins**: Standard-ReportLab-Margins
- **Page Breaks**: Automatisch bei Bedarf

---

## ✅ Zusammenfassung

Der PDF Generator bietet:
- ✅ Professionelle PDF-Spielberichte
- ✅ Vollständige Informationen (Spiel, Statistiken, Events)
- ✅ Ansprechendes Design
- ✅ Einfacher Download
- ✅ ReportLab-basiert (stabil, zuverlässig)

**Wichtig**: Generiert PDFs on-demand (nur bei Bedarf).

