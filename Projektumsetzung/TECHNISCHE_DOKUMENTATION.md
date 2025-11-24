# Technische Dokumentation - Unihockey Statistik-System

Diese Dokumentation beschreibt detailliert die Architektur, Funktionsweise und Kommunikation aller Komponenten des Systems.

## 📋 Inhaltsverzeichnis

1. [System-Architektur](#system-architektur)
2. [Backend (FastAPI)](#backend-fastapi)
3. [Machine Learning Modelle](#machine-learning-modelle)
4. [Zusammenfassungsgenerierung](#zusammenfassungsgenerierung)
5. [Dashboard-Architektur](#dashboard-architektur)
6. [Kommunikation zwischen Komponenten](#kommunikation-zwischen-komponenten)
7. [Datenfluss](#datenfluss)

---

## System-Architektur

Das System besteht aus drei Hauptkomponenten:

```
┌─────────────────────────────────────────────────────────────┐
│                    Spiel-Interface-Dashboard                  │
│                    (Port 8501)                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Layout     │  │  Callbacks   │  │   Services    │     │
│  │  Components  │  │  (Dash)      │  │  (API/WS)     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└────────────────────────────┬────────────────────────────────┘
                             │
                             │ HTTP REST API
                             │ WebSocket
                             │
┌────────────────────────────▼────────────────────────────────┐
│                    Backend (FastAPI)                         │
│                    (Port 8000)                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Models     │  │     CRUD     │  │   Routes     │     │
│  │ (SQLAlchemy) │  │  Operations  │  │  (REST/WS)   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              SQLite Database (unihockey.db)          │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────┘
                             │
                             │ HTTP REST API
                             │
┌────────────────────────────▼────────────────────────────────┐
│                    Liveticker-Dashboard                       │
│                    (Port 8502)                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Layout     │  │  Callbacks   │  │   Services    │     │
│  │  Components  │  │  (Dash)      │  │  (API/ML)    │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         Machine Learning Module                       │   │
│  │  ┌──────────────┐  ┌──────────────┐                 │   │
│  │  │  Prediction  │  │   Feature    │                 │   │
│  │  │    Model     │  │ Engineering  │                 │   │
│  │  └──────────────┘  └──────────────┘                 │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## Backend (FastAPI)

### Architektur

Das Backend ist eine REST-API mit WebSocket-Unterstützung, die auf FastAPI basiert.

**Technologie-Stack:**
- **Framework**: FastAPI
- **ORM**: SQLAlchemy
- **Datenbank**: SQLite (standardmäßig, PostgreSQL möglich)
- **WebSocket**: Native FastAPI WebSocket-Support

### Datenmodelle

#### 1. Player (Spieler)
```python
- id: int (Primary Key)
- name: str
- role: PlayerRole (FIELD_PLAYER | GOALKEEPER)
```

#### 2. Game (Spiel)
```python
- id: int (Primary Key)
- opponent_name: str
- game_date: datetime
- status: GameStatus (setup | running | finished)
- current_time: int (Sekunden)
- narrative_summary: str (optional, für Zusammenfassung)
```

#### 3. GamePlayer (Spieler-Zuordnung)
```python
- id: int (Primary Key)
- game_id: int (Foreign Key → Game)
- player_id: int (Foreign Key → Player)
- line_number: int (1, 2, 3)
- is_goalkeeper: bool
```

#### 4. Event (Spiel-Event)
```python
- id: int (Primary Key)
- game_id: int (Foreign Key → Game)
- event_type: str (goal, assist, penalty, plus, minus, etc.)
- player_id: int (Foreign Key → Player, optional)
- game_time: int (Sekunden)
- timestamp: datetime
- is_deleted: bool (für Undo-Funktion)
```

### API-Endpunkte

#### Players
- `GET /api/players` - Alle Spieler
- `GET /api/players/{id}` - Einzelner Spieler
- `POST /api/players` - Spieler erstellen

#### Games
- `GET /api/games` - Alle Spiele (optional: `?status=running`)
- `GET /api/games/{id}` - Einzelnes Spiel mit Details
- `POST /api/games` - Spiel erstellen
- `PATCH /api/games/{id}/status` - Status aktualisieren
- `PUT /api/games/{id}/narrative-summary` - Zusammenfassung speichern
- `DELETE /api/games/{id}` - Spiel löschen

#### Events
- `GET /api/events/games/{game_id}` - Alle Events eines Spiels
- `GET /api/events/games/{game_id}/statistics` - Statistiken
- `POST /api/events` - Event erstellen
- `DELETE /api/events/{id}` - Event löschen (Undo)

#### WebSocket
- `WS /ws/{game_id}` - Live-Updates für ein Spiel

### WebSocket-Funktionalität

Das Backend sendet automatisch WebSocket-Nachrichten bei:
- Neuen Events
- Event-Löschungen
- Status-Änderungen

**Nachrichten-Format:**
```json
{
  "type": "event_created" | "event_deleted" | "status_changed",
  "data": { ... }
}
```

---

## Machine Learning Modelle

Das System verwendet drei ML-Modelle für verschiedene Vorhersagen.

### 1. Hauptmodell (Siegwahrscheinlichkeit)

**Zweck**: Vorhersage der Siegwahrscheinlichkeit basierend auf aktuellen Spiel-Daten

**Modell-Typ**: `SGDClassifier` (Online Learning)
- **Loss-Funktion**: `log_loss` (Logistic Regression)
- **Learning Rate**: `adaptive`
- **Initial Learning Rate**: `0.01`

**Features** (15 Features):
1. `current_score_diff` - Aktueller Tordifferenz (eigene Tore - Gegner Tore)
2. `time_elapsed` - Verstrichene Spielzeit (normalisiert 0-1)
3. `time_remaining` - Verbleibende Spielzeit (normalisiert 0-1)
4. `shots_on_goal` - Anzahl Tore
5. `assists` - Anzahl Assists
6. `penalties` - Anzahl Strafen
7. `bully_won` - Gewonnene Bullys
8. `bully_lost` - Verlorene Bullys
9. `powerplay_opportunities` - Powerplay-Gelegenheiten
10. `boxplay_opportunities` - Boxplay-Gelegenheiten
11. `total_plus` - Gesamt Plus-Events
12. `total_minus` - Gesamt Minus-Events
13. `plus_minus_diff` - Plus/Minus-Differenz
14. `momentum` - Momentum (letzte 5 Minuten)
15. `player_performance` - Durchschnittliche Spieler-Performance

**Training**:
- Wird trainiert nach dem **1. beendeten Spiel**
- Verwendet **Online Learning** (`partial_fit`) für kontinuierliche Updates
- Label: `1` = Sieg, `0` = Niederlage/Unentschieden

**Vorhersage**:
- Gibt Wahrscheinlichkeit für Sieg (0-100%) zurück
- Wird nur angezeigt ab dem **3. beendeten Spiel**

### 2. Event-Modell (Nächstes Event)

**Zweck**: Vorhersage des nächsten Events (Tor, Strafe) und welcher Spieler

**Modell-Typ**: `RandomForestClassifier`
- **Anzahl Bäume**: 50
- **Random State**: 42

**Features** (6 Features):
1. `current_score_diff` - Aktueller Tordifferenz
2. `time_elapsed` - Verstrichene Spielzeit
3. `momentum` - Momentum
4. `plus_minus_diff` - Plus/Minus-Differenz
5. `own_goals` - Anzahl eigene Tore
6. `opponent_goals` - Anzahl Gegner-Tore

**Labels**:
- `goal_own` - Eigenes Tor
- `goal_opponent` - Gegner-Tor
- `penalty_own` - Eigene Strafe

**Spieler-Vorhersage**:
- Separates `RandomForestClassifier`-Modell für Spieler-IDs
- Wird nur für `goal_own` und `penalty_own` verwendet
- Fallback auf Heuristik (bester Scorer, etc.)

**Training**:
- Wird trainiert nach dem **2. beendeten Spiel**
- Benötigt mindestens **10 Beispiele**
- Retrainiert bei neuen Spielen

### 3. Linien-Performance-Modell

**Zweck**: Vorhersage der Plus/Minus-Performance pro Linie am Spielanfang basierend auf Spieler-Performance und historischer Linien-Performance

**Modell-Typ**: `RandomForestRegressor`
- **Anzahl Bäume**: 50
- **Random State**: 42

**Features** (9 Features):
1. `current_score_diff` - Aktueller Tordifferenz (am Anfang des Spiels = 0)
2. `time_elapsed` - Verstrichene Spielzeit (am Anfang = 0.0)
3. `time_remaining` - Verbleibende Spielzeit (am Anfang = 1.0)
4. `momentum` - Momentum (am Anfang = 0)
5. `line_number` - Linien-Nummer (1, 2, 3)
6. `avg_player_plus_minus` - **Durchschnittliches Plus/Minus der Spieler in dieser Linie** (aus vorherigen Spielen)
7. `avg_line_plus_minus` - **Historische Linien-Performance** (wie hat diese Linie in vorherigen Spielen abgeschnitten)
8. `player_games_played` - Normalisierte Anzahl Spiele der Spieler (max 10)
9. `line_games_played` - Normalisierte Anzahl Spiele dieser Linie (max 10)

**Training**:
- Wird trainiert nach dem **2. beendeten Spiel**
- Verwendet **ALLE Events aus dem ganzen Spiel** (nicht nur die ersten 10 Minuten)
- Berechnet das **finale Plus/Minus pro Linie** aus `LINE_PLUS` und `LINE_MINUS` Events
- Features werden am **Anfang des Spiels** extrahiert (current_time = 0)
- **Berücksichtigt Spieler-Performance**: Berechnet durchschnittliches Plus/Minus der Spieler in dieser Linie aus vorherigen Spielen
- **Berücksichtigt historische Linien-Performance**: Berechnet wie diese spezifische Linie in vorherigen Spielen abgeschnitten hat
- Benötigt mindestens **10 Beispiele**
- Label: Finales Plus/Minus-Wert pro Linie (aus dem ganzen Spiel)

**Vorhersage**:
- Wird am **Anfang des Spiels** gemacht (wenn current_time ≤ 5 Minuten)
- Verwendet Features, die am Anfang verfügbar sind (Score-Diff = 0, Zeit = 0, etc.)
- **Berücksichtigt die aktuellen Spieler in der Linie**: Berechnet deren durchschnittliche Performance aus vorherigen Spielen
- **Berücksichtigt historische Performance dieser Linie**: Wie hat diese Linie-Kombination in vorherigen Spielen abgeschnitten
- Gibt vorhergesagtes finales Plus/Minus für jede Linie zurück
- Nach 5 Minuten wird das aktuelle Plus/Minus angezeigt (keine Vorhersage mehr)

**Hilfsfunktionen**:
- `_get_player_performance_history()`: Berechnet durchschnittliches Plus/Minus der Spieler aus vorherigen Spielen
- `_get_line_performance_history()`: Berechnet historische Linien-Performance basierend auf `LINE_PLUS`/`LINE_MINUS` Events

### Feature Engineering

Die Feature-Extraktion erfolgt in `feature_engineering.py`:

**Wichtige Funktionen**:
- `extract_features()` - Extrahiert alle Features aus Spiel-Daten
- `calculate_score_diff()` - Berechnet Tordifferenz (mit `player_ids_set` für korrekte Zuordnung)
- `calculate_momentum()` - Berechnet Momentum aus letzten 5 Minuten
- `calculate_player_performance()` - Berechnet durchschnittliche Spieler-Performance

**Kritisch**: `player_ids_set` muss korrekt übergeben werden, damit Tore richtig zugeordnet werden!

### Modell-Persistenz

**Gespeicherte Dateien** (im `ml/ml/` Ordner):
- `model.pkl` - Hauptmodell + Scaler
- `next_event_model.pkl` - Event-Modell + LabelEncoder
- `next_event_player_model.pkl` - Spieler-Modell + LabelEncoder
- `line_performance_model.pkl` - Linien-Modell
- `trained_games.json` - Liste der trainierten Spiel-IDs
- `predictions_history.json` - Historie der Vorhersagen
- `accuracy_history.json` - Genauigkeits-Metriken

### Online Learning

Das Hauptmodell verwendet **Online Learning**:
- `partial_fit()` wird nach jedem Event aufgerufen (Live-Update)
- Verwendet temporäres Label basierend auf aktuellem Score-Diff
- Sehr kleine Learning-Rate für Live-Updates
- Nach Spielende wird mit korrektem Label retrainiert

### Genauigkeits-Tracking

Das System trackt automatisch:
- **Accuracy**: Gesamt-Genauigkeit
- **Precision**: Präzision (Sieg-Vorhersagen)
- **Recall**: Recall (Sieg-Vorhersagen)
- **F1-Score**: Harmonisches Mittel aus Precision und Recall

Wird in `accuracy_history.json` gespeichert.

---

## Zusammenfassungsgenerierung

### Ablauf

1. **Spiel wird beendet** (im Spiel-Interface-Dashboard)
2. **Automatische Generierung** wird ausgelöst
3. **Zwei Optionen**:
   - **ChatGPT-Integration** (falls aktiviert)
   - **Standard-Generierung** (Fallback)

### ChatGPT-Integration

**Aktivierung**:
- Erstellen Sie eine `.env` Datei im `dashboard_liveticker` Ordner:
  ```env
  OPENAI_API_KEY=ihr-api-key-hier
  OPENAI_MODEL=gpt-3.5-turbo
  ```

**Funktionsweise** (`chatgpt_generator.py`):
1. Extrahiert Spiel-Daten (Gegner, Finalstand, Top-Scorer, etc.)
2. Erstellt Prompt für ChatGPT:
   - Stil: Sportreporter
   - Abwechslungsreiche Formulierungen
   - 3-5 Absätze, 200-300 Wörter
   - Erwähnt wichtige Momente, Top-Scorer, Teamleistung
3. Ruft OpenAI API auf
4. Speichert generierten Text in Datenbank

**Fallback**:
- Bei Fehler (z.B. API-Key ungültig, Quota überschritten)
- Wird automatisch auf Standard-Generierung zurückgegriffen

### Standard-Generierung

**Funktionsweise** (`navigation_callbacks.py`, `_generate_narrative_report`):
1. Extrahiert Spiel-Daten:
   - Gegner-Name
   - Finalstand
   - Top-Scorer
   - Wichtige Events
2. Erstellt strukturierten Text:
   - Einleitung mit Gegner und Finalstand
   - Top-Scorer-Erwähnung
   - Wichtige Spiel-Momente
   - Teamleistung
3. Speichert in Datenbank

### Speicherung

Die Zusammenfassung wird in der `games` Tabelle gespeichert:
- Spalte: `narrative_summary` (TEXT, max 5000 Zeichen)
- Endpoint: `PUT /api/games/{id}/narrative-summary`

### Anzeige

Im **Liveticker-Dashboard** → **Spielbericht**:
- Zeigt gespeicherte Zusammenfassung
- Falls keine vorhanden: Generiert neue (einmalig)
- Kompakte Statistiken (Spieler + Linien)
- PDF-Download möglich

---

## Dashboard-Architektur

### Spiel-Interface-Dashboard (Port 8501)

**Zweck**: Datenerfassung während des Spiels

**Technologie-Stack**:
- **Framework**: Dash (Plotly)
- **UI**: Dash Bootstrap Components
- **Kommunikation**: REST API + WebSocket

**Hauptkomponenten**:

#### 1. Layout (`layout/`)
- `home_layout.py` - Startseite
- `game_setup_layout.py` - Spiel-Erstellung
- `game_play_layout.py` - Spiel-Interface (Hauptansicht)
- `game_summary_layout.py` - Spiel-Zusammenfassung

#### 2. Callbacks (`callbacks/`)
- `navigation_callbacks.py` - Navigation, Spiel-Erstellung, Zusammenfassungsgenerierung
- `game_callbacks.py` - Spiel-Verwaltung
- `event_callbacks.py` - Event-Erfassung
- `player_callbacks.py` - Spieler-Verwaltung
- `timer_callbacks.py` - Timer-Funktionalität
- `offline_callbacks.py` - Offline-Modus (geplant)

#### 3. Services (`services/`)
- `api_client.py` - REST API Client
- `websocket_client.py` - WebSocket Client
- `websocket_sender.py` - WebSocket Sender
- `local_db.py` - Lokale SQLite-Datenbank (Offline-Modus)
- `sync_manager.py` - Synchronisation (Offline-Modus)

**Funktionalität**:
- Spiel-Erstellung mit Spieler-Auswahl
- Timer mit automatischen Phasenwechseln
- Event-Erfassung (Tore, Assists, Strafen, Plus/Minus)
- Rückgängig-Funktion
- Automatische Zusammenfassungsgenerierung bei Spielende

### Liveticker-Dashboard (Port 8502)

**Zweck**: Live-Anzeige, Statistiken, KI-Vorhersagen, Spielberichte

**Technologie-Stack**:
- **Framework**: Dash (Plotly)
- **UI**: Dash Bootstrap Components
- **Kommunikation**: REST API + WebSocket
- **ML**: scikit-learn

**Hauptkomponenten**:

#### 1. Layout (`layout/`)
- `home_layout.py` - Startseite
- `liveticker_layout.py` - Live-Event-Timeline
- `statistics_layout.py` - Detaillierte Statistiken
- `game_report_layout.py` - Spielbericht mit Zusammenfassung
- `predictions_layout.py` - KI-Vorhersagen

#### 2. Callbacks (`callbacks/`)
- `liveticker_callbacks.py` - Live-Event-Anzeige, Timer, Score
- `statistics_callbacks.py` - Statistik-Berechnung und -Anzeige
- `predictions_callbacks.py` - ML-Vorhersagen
- `report_callbacks.py` - Spielbericht-Anzeige, PDF-Generator
- `websocket_callbacks.py` - WebSocket-Integration

#### 3. Services (`services/`)
- `api_client.py` - REST API Client
- `websocket_client.py` - WebSocket Client
- `chatgpt_generator.py` - ChatGPT-Integration
- `pdf_generator.py` - PDF-Generator

#### 4. ML (`ml/`)
- `prediction_model.py` - Haupt-ML-Modell
- `feature_engineering.py` - Feature-Extraktion

**Funktionalität**:
- Live-Event-Timeline (Auto-Update alle 2 Sekunden)
- Detaillierte Statistiken (Spieler, Linien, Team)
- KI-Vorhersagen (Siegwahrscheinlichkeit, nächste Events, Linien-Performance)
- Spielbericht mit Zusammenfassung
- PDF-Download

---

## Kommunikation zwischen Komponenten

### 1. Spiel-Interface → Backend

**REST API** (HTTP):
- `POST /api/games` - Spiel erstellen
- `GET /api/games/{id}` - Spiel-Details laden
- `POST /api/events` - Event erstellen
- `GET /api/events/games/{game_id}` - Events laden
- `DELETE /api/events/{id}` - Event löschen (Undo)
- `PATCH /api/games/{id}/status` - Status aktualisieren
- `PUT /api/games/{id}/narrative-summary` - Zusammenfassung speichern

**WebSocket**:
- `WS /ws/{game_id}` - Live-Updates empfangen

**Implementierung**: `dashboard_game_interface/services/api_client.py`

### 2. Liveticker → Backend

**REST API** (HTTP):
- `GET /api/games` - Alle Spiele
- `GET /api/games/{id}` - Spiel-Details
- `GET /api/events/games/{game_id}` - Events
- `GET /api/events/games/{game_id}/statistics` - Statistiken
- `PUT /api/games/{id}/narrative-summary` - Zusammenfassung speichern

**WebSocket**:
- `WS /ws/{game_id}` - Live-Updates empfangen
- Trigger für ML-Modell-Updates

**Implementierung**: `dashboard_liveticker/services/api_client.py`

### 3. Liveticker → ML-Modell

**Direkter Aufruf** (Python):
- `prediction_model.predict()` - Vorhersage erstellen
- `prediction_model.update_after_event()` - Live-Update nach Event

**Datenfluss**:
1. Liveticker lädt Spiel-Daten via API
2. Ruft `prediction_model.predict()` auf
3. Modell extrahiert Features
4. Modell macht Vorhersage
5. Vorhersage wird im Dashboard angezeigt

**Implementierung**: `dashboard_liveticker/callbacks/predictions_callbacks.py`

### 4. Backend → WebSocket-Clients

**WebSocket-Nachrichten**:
- `event_created` - Neues Event
- `event_deleted` - Event gelöscht
- `status_changed` - Status geändert

**Implementierung**: `backend/app/websocket/manager.py`

---

## Datenfluss

### Spiel-Erstellung

```
1. Spiel-Interface: Benutzer erstellt Spiel
   ↓
2. POST /api/games → Backend
   ↓
3. Backend: Erstellt Game + GamePlayer Einträge
   ↓
4. Backend: Speichert in Datenbank
   ↓
5. Backend: Sendet WebSocket-Nachricht (status_changed)
   ↓
6. Liveticker: Empfängt Update, lädt neues Spiel
```

### Event-Erfassung

```
1. Spiel-Interface: Benutzer klickt auf Event-Button
   ↓
2. POST /api/events → Backend
   ↓
3. Backend: Erstellt Event, speichert in Datenbank
   ↓
4. Backend: Sendet WebSocket-Nachricht (event_created)
   ↓
5. Liveticker: Empfängt Update
   ↓
6. Liveticker: Lädt Events neu, aktualisiert Anzeige
   ↓
7. Liveticker: Trigger ML-Update (update_after_event)
   ↓
8. ML-Modell: Macht neue Vorhersage
   ↓
9. Liveticker: Zeigt aktualisierte Vorhersage
```

### Spiel beenden

```
1. Spiel-Interface: Benutzer klickt "Spiel beenden"
   ↓
2. PATCH /api/games/{id}/status → Backend (status=finished)
   ↓
3. Backend: Aktualisiert Status, speichert
   ↓
4. Spiel-Interface: Generiert Zusammenfassung
   ↓
5. PUT /api/games/{id}/narrative-summary → Backend
   ↓
6. Backend: Speichert Zusammenfassung
   ↓
7. Liveticker: Lädt Spielbericht mit Zusammenfassung
```

### ML-Training

```
1. Spiel wird beendet
   ↓
2. Liveticker: Ruft prediction_model.predict() auf
   ↓
3. Modell: Prüft ob neue beendete Spiele vorhanden
   ↓
4. Modell: Trainiert/aktualisiert Modelle
   ↓
5. Modell: Speichert Modelle in .pkl Dateien
   ↓
6. Modell: Macht Vorhersage für aktuelles Spiel
   ↓
7. Liveticker: Zeigt Vorhersage (ab 3. Spiel)
```

---

## Zusammenfassung

Das System ist eine vollständig integrierte Lösung mit:

- **Backend**: REST-API + WebSocket für Datenverwaltung
- **ML-Modelle**: Drei Modelle für verschiedene Vorhersagen
- **Zusammenfassungen**: Automatische Generierung (ChatGPT oder Standard)
- **Dashboards**: Zwei Dashboards für Datenerfassung und Anzeige
- **Kommunikation**: REST API + WebSocket für Echtzeit-Updates

Alle Komponenten arbeiten nahtlos zusammen und ermöglichen eine vollständige Statistik- und Analyse-Lösung für Unihockey-Spiele.

---

**Für weitere Details siehe:**
- [ML-Modell Analyse](dashboard_liveticker/ml/MODELL_ANALYSE.md)
- [Backend README](backend/README.md)
- [Spiel-Interface README](dashboard_game_interface/README.md)
- [Liveticker README](dashboard_liveticker/README.md)

