# ChatGPT Generator Analyse: Narrative Zusammenfassungen

Diese Dokumentation beschreibt die ChatGPT-Integration für variierende Spielzusammenfassungen.

---

## 📋 Übersicht

Der **ChatGPT Generator** generiert narrative, journalistische Spielzusammenfassungen mit Hilfe der OpenAI API.

**Verwendung**: Nur im Liveticker-Dashboard  
**Optional**: Funktioniert auch ohne API-Key (mit Standard-Zusammenfassung)

---

## 🔧 Funktionsweise

### Initialisierung

```python
class ChatGPTGenerator:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        self.enabled = OPENAI_AVAILABLE and self.api_key is not None
```

**Prüfungen**:
1. Ist OpenAI-Bibliothek installiert?
2. Ist `OPENAI_API_KEY` gesetzt?
3. Wenn beides: Integration aktiviert

### Konfiguration

**Umgebungsvariablen** (`.env` Datei):
```env
OPENAI_API_KEY=ihr-api-key-hier
OPENAI_MODEL=gpt-3.5-turbo
```

**Standard-Modell**: `gpt-3.5-turbo` (kostengünstig, schnell)

---

## 📝 Prompt-Generierung

### Daten-Vorbereitung

```python
# Berechnet Finalstand
own_score = 0
opponent_score = 0
for event in active_events:
    if event.get("event_type") == "goal":
        if player_id in player_ids_set:
            own_score += 1
        else:
            opponent_score += 1

# Extrahiert Top-Scorer
top_scorer_id = max(player_goals.items(), key=lambda x: x[1])[0]
top_scorer_name = player_names.get(top_scorer_id, "Unbekannt")
top_scorer_goals = player_goals.get(top_scorer_id, 0)
```

### Prompt-Struktur

```
Erstelle eine spannende, journalistische Spielzusammenfassung für ein Unihockey-Spiel.

Spiel-Daten:
- Gegner: {opponent_name}
- Finalstand: {own_score}:{opponent_score} für die Wygorazzi
- Top-Scorer: {top_scorer_name} mit {top_scorer_goals} Tor(en)
- Gesamt-Tore: {total_goals}
- Gesamt-Assists: {total_assists}

Anforderungen:
- Schreibe im Stil eines Sportreporters
- Verwende abwechslungsreiche Formulierungen
- Erwähne wichtige Momente des Spiels
- Erwähne den Top-Scorer
- Erwähne die Teamleistung
- 3-5 Absätze, insgesamt etwa 200-300 Wörter
- Professionell, aber lebendig geschrieben
```

---

## 🤖 API-Aufruf

### Request

```python
response = self.client.chat.completions.create(
    model=self.model,
    messages=[
        {
            "role": "system",
            "content": "Du bist ein erfahrener Sportreporter..."
        },
        {
            "role": "user",
            "content": prompt
        }
    ],
    max_tokens=500,
    temperature=0.8
)
```

**Parameter**:
- **`model`**: `gpt-3.5-turbo` (Standard)
- **`max_tokens`**: 500 (begrenzt Länge)
- **`temperature`**: 0.8 (höhere Variation)

**System-Message**: Definiert Rolle als Sportreporter

### Response

```python
generated_text = response.choices[0].message.content.strip()
```

- Extrahiert generierten Text
- Entfernt Whitespace

---

## 🔄 Fallback-Mechanismus

### Wenn API nicht verfügbar

```python
if not self.enabled:
    return base_narrative
```

**Fallback**: Standard-Zusammenfassung wird verwendet

### Wenn API-Fehler auftritt

```python
except Exception as e:
    print(f"⚠️  Fehler bei ChatGPT-Generierung: {e}")
    return base_narrative
```

**Fallback**: Standard-Zusammenfassung wird verwendet

---

## 💰 Kosten

### GPT-3.5-Turbo
- **Kosten**: ~$0.002 pro 1K Tokens
- **Typische Zusammenfassung**: ~500 Tokens
- **Kosten pro Zusammenfassung**: ~$0.001

### Optimierungen
- **`max_tokens=500`**: Begrenzt Länge
- **Nur bei Bedarf**: Wird nur generiert, wenn PDF erstellt wird
- **Caching**: Könnte implementiert werden (aktuell nicht)

---

## 🎯 Verwendung

### Im Report Callback

```python
# Generiere narrative Zusammenfassung
narrative = chatgpt_generator.generate_narrative(
    game=game,
    events=events,
    statistics=statistics,
    player_names=player_names,
    base_narrative=standard_narrative
)
```

**Parameter**:
- `game`: Spiel-Daten
- `events`: Liste der Events
- `statistics`: Berechnete Statistiken
- `player_names`: Dictionary mit Spieler-Namen
- `base_narrative`: Fallback-Zusammenfassung

---

## ✅ Zusammenfassung

Der ChatGPT Generator bietet:
- ✅ Variierende, journalistische Zusammenfassungen
- ✅ Automatische Generierung aus Spiel-Daten
- ✅ Fallback-Mechanismus (funktioniert auch ohne API)
- ✅ Kostengünstig (GPT-3.5-Turbo)
- ✅ Konfigurierbar (Modell, API-Key)

**Wichtig**: Funktioniert auch ohne API-Key (verwendet dann Standard-Zusammenfassung).

