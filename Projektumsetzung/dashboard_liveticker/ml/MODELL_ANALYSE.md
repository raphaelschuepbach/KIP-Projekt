# Vollständige Modell-Analyse

Diese Dokumentation beschreibt alle Machine-Learning-Modelle im Unihockey Statistik-System im Detail.

---

## 📊 Übersicht der Modelle

Das System verwendet **4 verschiedene ML-Modelle** für unterschiedliche Vorhersageaufgaben:

1. **Hauptmodell (Siegwahrscheinlichkeit)** - `SGDClassifier` mit Online Learning
2. **Event-Modell (Nächstes Event)** - `RandomForestClassifier` für Event-Typ-Vorhersage
3. **Event-Spieler-Modell (Welcher Spieler)** - `RandomForestClassifier` für Spieler-Vorhersage
4. **Linien-Performance-Modell (Plus/Minus)** - `RandomForestRegressor` für Linien-Performance am Spielanfang

---

## 1. Hauptmodell: Siegwahrscheinlichkeit

### 🎯 Zweck
Vorhersage der Wahrscheinlichkeit, dass das eigene Team das Spiel gewinnt, basierend auf dem aktuellen Spielzustand.

### 🔧 Algorithmus
- **Modell**: `SGDClassifier` (Stochastic Gradient Descent Classifier)
- **Loss-Funktion**: `log_loss` (Logistische Regression)
- **Learning-Rate**: `adaptive` mit initialem `eta0=0.01`
- **Random State**: `42` (für Reproduzierbarkeit)
- **Lernmethode**: **Online Learning** mit `partial_fit()`

### 📈 Features (15 Features)

Das Modell verwendet folgende Features, die aus Spiel-Events extrahiert werden:

1. **`current_score_diff`**: Aktuelle Tordifferenz (eigene Tore - Gegner Tore)
2. **`time_elapsed`**: Verstrichene Spielzeit (normalisiert auf 0-1, basierend auf 3000 Sekunden)
3. **`time_remaining`**: Verbleibende Spielzeit (normalisiert auf 0-1)
4. **`shots_on_goal`**: Anzahl eigener Tore
5. **`assists`**: Anzahl Assists
6. **`penalties`**: Anzahl Strafen
7. **`bully_won`**: Anzahl gewonnener Bullys
8. **`bully_lost`**: Anzahl verlorener Bullys
9. **`powerplay_opportunities`**: Anzahl Powerplay-Situationen
10. **`boxplay_opportunities`**: Anzahl Boxplay-Situationen
11. **`total_plus`**: Gesamtzahl Plus-Events
12. **`total_minus`**: Gesamtzahl Minus-Events
13. **`plus_minus_diff`**: Differenz zwischen Plus und Minus
14. **`momentum`**: Momentum der letzten 5 Minuten (gewichtete Events)
15. **`player_performance`**: Durchschnittliche Spieler-Performance

### 🎓 Training

#### Initiales Training
- **Mindestanzahl Spiele**: 1 beendetes Spiel
- **Datenquelle**: Alle beendeten Spiele aus der Datenbank
- **Label**: 
  - `1` = Sieg (eigene Tore > Gegner Tore)
  - `0` = Niederlage oder Unentschieden (eigene Tore ≤ Gegner Tore)

#### Training-Prozess
1. Für jedes beendete Spiel:
   - Events werden geladen und gefiltert (keine gelöschten Events)
   - `player_ids_set` wird extrahiert (alle Spieler des eigenen Teams)
   - Finaler Spielstand wird berechnet
   - Features werden extrahiert (mit `current_time=3600` für vollständiges Spiel)
   - Label wird basierend auf Finalstand erstellt

2. Feature-Normalisierung:
   - `StandardScaler` wird verwendet
   - Features werden auf Mittelwert 0 und Standardabweichung 1 skaliert

3. Modell-Training:
   - Wenn Modell noch nicht existiert: Neues `SGDClassifier` wird erstellt
   - `partial_fit()` wird verwendet für Online Learning
   - Klassen: `[0, 1]` (Niederlage/Unentschieden, Sieg)

#### Online Learning (Aktualisierung)
- **Trigger**: Nach jedem beendeten Spiel
- **Methode**: `_update_model_with_new_games()`
- Nur neue beendete Spiele werden verwendet (tracked via `trained_game_ids`)
- `partial_fit()` wird verwendet, um das Modell inkrementell zu aktualisieren

#### Live-Updates (Optional)
- **Trigger**: Nach jedem Event während eines laufenden Spiels
- **Methode**: `update_after_event()`
- **Proxy-Label**: `1` wenn `score_diff > 0`, sonst `0`
- **Hinweis**: Verwendet sehr kleine Learning-Rate, da Label nur ein Proxy ist

### 🔮 Vorhersage

#### Prozess
1. Features werden aus aktuellem Spielzustand extrahiert
2. Features werden mit `StandardScaler` normalisiert
3. `predict_proba()` wird verwendet für Wahrscheinlichkeiten
4. Ergebnis: Wahrscheinlichkeit für Klasse `1` (Sieg)

#### Ausgabe
```python
{
    "win_probability": 0.75,  # 75% Siegwahrscheinlichkeit
    "confidence": "high"      # oder "medium", "low"
}
```

### 📊 Modell-Persistenz
- **Speicherort**: `./ml/model.pkl`
- **Format**: `joblib` (enthält `model` und `scaler`)
- **Laden**: Automatisch beim Start der `PredictionModel` Klasse
- **Speichern**: Nach jedem Training

### ⚠️ Fallback
- Wenn Modell nicht trainiert ist: Keine Vorhersage (wird nicht angezeigt)
- Mindestens 1 beendetes Spiel erforderlich

---

## 2. Event-Modell: Nächstes Event

### 🎯 Zweck
Vorhersage des nächsten Event-Typs, der im Spiel passieren wird (Tor, Strafe, etc.).

### 🔧 Algorithmus
- **Modell**: `RandomForestClassifier`
- **Anzahl Bäume**: `50` (`n_estimators=50`)
- **Random State**: `42`
- **Label-Encoding**: `LabelEncoder` für Event-Typen

### 📈 Features (6 Features)

1. **`current_score_diff`**: Aktuelle Tordifferenz
2. **`time_elapsed`**: Verstrichene Spielzeit (normalisiert)
3. **`momentum`**: Momentum der letzten 5 Minuten
4. **`plus_minus_diff`**: Differenz zwischen Plus und Minus
5. **`own_goals`**: Anzahl eigener Tore bisher
6. **`opponent_goals`**: Anzahl Gegner-Tore bisher

### 🎓 Training

#### Voraussetzungen
- **Mindestanzahl Spiele**: 2 beendete Spiele
- **Mindestanzahl Beispiele**: 10 Event-Sequenzen

#### Training-Prozess
1. Für jedes beendete Spiel:
   - Events werden chronologisch sortiert
   - Für jedes Event (ab Index 1):
     - Vorherige Events werden als Kontext verwendet
     - Features werden aus vorherigen Events extrahiert
     - Nächstes Event wird als Label verwendet

2. Label-Kategorien:
   - **`goal_own`**: Eigenes Tor
   - **`goal_opponent`**: Gegner-Tor
   - **`penalty_own`**: Eigene Strafe
   - Andere Events werden übersprungen

3. Modell-Training:
   - `LabelEncoder` kodiert Event-Typen in Zahlen
   - `RandomForestClassifier` wird trainiert
   - Modell wird gespeichert in `next_event_model.pkl`

### 🔮 Vorhersage

#### Prozess
1. Features werden aus aktuellem Spielzustand extrahiert
2. `predict()` wird verwendet für Event-Typ
3. `LabelEncoder.inverse_transform()` dekodiert die Vorhersage
4. Spieler-Vorhersage erfolgt separat (siehe Event-Spieler-Modell)

#### Ausgabe
```python
{
    "type": "goal_own",        # oder "goal_opponent", "penalty_own"
    "player_id": 5,            # Vorhergesagter Spieler (falls relevant)
    "assist_player_id": 3      # Vorhergesagter Assist-Spieler (falls relevant)
}
```

### ⚠️ Fallback
Wenn Modell nicht trainiert ist, wird eine **Heuristik** verwendet:
- Basierend auf historischen Daten (beste Torschützen, häufigste Strafen)
- Berücksichtigt aktuelle Spielsituation (Momentum, Score-Diff)

### 📊 Modell-Persistenz
- **Speicherort**: `./ml/next_event_model.pkl`
- **Format**: `joblib` (enthält `model` und `label_encoder`)

---

## 3. Event-Spieler-Modell: Welcher Spieler

### 🎯 Zweck
Vorhersage, welcher Spieler das nächste Event verursacht (Tor oder Strafe).

### 🔧 Algorithmus
- **Modell**: `RandomForestClassifier`
- **Anzahl Bäume**: `50` (`n_estimators=50`)
- **Random State**: `42`
- **Label-Encoding**: `LabelEncoder` für Spieler-IDs

### 📈 Features (6 Features)
Identisch zum Event-Modell:
1. `current_score_diff`
2. `time_elapsed`
3. `momentum`
4. `plus_minus_diff`
5. `own_goals`
6. `opponent_goals`

### 🎓 Training

#### Voraussetzungen
- **Mindestanzahl Beispiele**: 10 Event-Sequenzen mit Spieler-Information
- **Nur für**: `goal_own` und `penalty_own` Events

#### Training-Prozess
1. Wird parallel zum Event-Modell trainiert
2. Für jedes `goal_own` oder `penalty_own` Event:
   - Features werden extrahiert (identisch zum Event-Modell)
   - Spieler-ID wird als Label verwendet
   - Assist-Spieler-ID wird ebenfalls gespeichert (für Tore)

3. Modell-Training:
   - `LabelEncoder` kodiert Spieler-IDs in Zahlen
   - `RandomForestClassifier` wird trainiert
   - Modell wird gespeichert in `next_event_player_model.pkl`

### 🔮 Vorhersage

#### Prozess
1. Wird nur verwendet, wenn Event-Modell `goal_own` oder `penalty_own` vorhersagt
2. Features werden aus aktuellem Spielzustand extrahiert
3. `predict()` wird verwendet für Spieler-ID
4. `LabelEncoder.inverse_transform()` dekodiert die Vorhersage

#### Ausgabe
- **Spieler-ID**: Vorhergesagter Spieler für Tor oder Strafe
- **Assist-Spieler-ID**: Vorhergesagter Assist-Spieler (nur für Tore)

### ⚠️ Fallback
Wenn Modell nicht trainiert ist, wird eine **Heuristik** verwendet:
- Basierend auf historischen Daten (beste Torschützen, häufigste Strafen)
- Berücksichtigt aktuelle Spielsituation

### 📊 Modell-Persistenz
- **Speicherort**: `./ml/next_event_player_model.pkl`
- **Format**: `joblib` (enthält `model` und `label_encoder`)

---

## 4. Linien-Performance-Modell: Plus/Minus am Spielanfang

### 🎯 Zweck
Vorhersage der Plus/Minus-Performance einer Linie am **Anfang des Spiels** (erste 5 Minuten), basierend auf:
- Spieler-spezifischen Features (Plus/Minus der Spieler in der Linie)
- Historischen Linien-Performance (wie hat diese Linie in vorherigen Spielen abgeschnitten)
- Aktuellen Spiel-Features

### 🔧 Algorithmus
- **Modell**: `RandomForestRegressor` (Regression, da Plus/Minus kontinuierlich ist)
- **Anzahl Bäume**: `50` (`n_estimators=50`)
- **Random State**: `42`

### 📈 Features (9 Features)

1. **`current_score_diff`**: Aktuelle Tordifferenz (am Anfang des Spiels: 0)
2. **`time_elapsed`**: Verstrichene Spielzeit (normalisiert, am Anfang: 0.0)
3. **`time_remaining`**: Verbleibende Spielzeit (normalisiert, am Anfang: 1.0)
4. **`momentum`**: Momentum (am Anfang: basierend auf ersten Events)
5. **`line_num`**: Linien-Nummer (1, 2 oder 3)
6. **`avg_player_plus_minus`**: Durchschnittliches Plus/Minus der Spieler in dieser Linie (aus vorherigen Spielen)
7. **`avg_line_plus_minus`**: Historische Linien-Performance (wie hat diese Linie in vorherigen Spielen abgeschnitten)
8. **`player_games_played`**: Normalisierte Anzahl Spiele der Spieler (max 10)
9. **`line_games_played`**: Normalisierte Anzahl Spiele dieser Linie (max 10)

### 🎓 Training

#### Voraussetzungen
- **Mindestanzahl Spiele**: 2 beendete Spiele
- **Mindestanzahl Beispiele**: 10 Linien-Performance-Datenpunkte

#### Training-Prozess
1. Für jedes beendete Spiel:
   - Events werden geladen und gefiltert
   - **Finales Plus/Minus pro Linie** wird berechnet aus **allen Events des ganzen Spiels**
   - **Wichtig**: Verwendet `LINE_PLUS` und `LINE_MINUS` Events (von Linien-Buttons), nicht Spieler-spezifische Plus/Minus
   - Für jede Linie (1, 2, 3):
     - Features werden am **Anfang des Spiels** extrahiert (`current_time=0`)
     - **Spieler-Performance** wird aus vorherigen Spielen berechnet (`_get_player_performance_history()`)
     - **Linien-Performance** wird aus vorherigen Spielen berechnet (`_get_line_performance_history()`)
     - Label: Finales Plus/Minus dieser Linie (aus dem ganzen Spiel)

2. Modell-Training:
   - `RandomForestRegressor` wird trainiert
   - Modell wird gespeichert in `line_performance_model.pkl`

#### Historische Performance-Berechnung

**Spieler-Performance** (`_get_player_performance_history()`):
- Berechnet durchschnittliches Plus/Minus der Spieler in dieser Linie
- Basierend auf allen vorherigen Spielen (aktuelles Spiel ausgeschlossen)
- Berücksichtigt Anzahl Spiele der Spieler

**Linien-Performance** (`_get_line_performance_history()`):
- Berechnet durchschnittliches Plus/Minus dieser spezifischen Linie
- Basierend auf allen vorherigen Spielen, in denen diese Linie gespielt hat
- Berücksichtigt Anzahl Spiele dieser Linie

### 🔮 Vorhersage

#### Zeitpunkt
- **Nur in den ersten 5 Minuten** (`current_time <= 300` Sekunden)
- Nach 5 Minuten: Aktuelles Plus/Minus wird verwendet (keine Vorhersage mehr)

#### Prozess
1. Features werden am Anfang des Spiels extrahiert
2. Spieler-Performance wird aus vorherigen Spielen berechnet
3. Linien-Performance wird aus vorherigen Spielen berechnet
4. Feature-Vektor wird erstellt
5. `predict()` wird verwendet für Plus/Minus-Vorhersage

#### Ausgabe
```python
{
    1: {"predicted_plus_minus": 2.5, "current_plus_minus": 0},
    2: {"predicted_plus_minus": 1.8, "current_plus_minus": 0},
    3: {"predicted_plus_minus": -0.5, "current_plus_minus": 0}
}
```

### ⚠️ Fallback
- Wenn Modell nicht trainiert ist: Aktuelles Plus/Minus wird verwendet (0 am Anfang)
- Wenn Spielzeit > 5 Minuten: Aktuelles Plus/Minus wird verwendet

### 📊 Modell-Persistenz
- **Speicherort**: `./ml/line_performance_model.pkl`
- **Format**: `joblib` (enthält `model`)

---

## 🔄 Modell-Lebenszyklus

### Initialisierung
1. Beim Start der `PredictionModel` Klasse:
   - Hauptmodell wird geladen (falls vorhanden)
   - Event-Modelle werden geladen (falls vorhanden)
   - Linien-Performance-Modell wird geladen (falls vorhanden)

### Training
1. **Hauptmodell**: Nach dem 1. beendeten Spiel
2. **Event-Modelle**: Nach dem 2. beendeten Spiel (mindestens 10 Beispiele)
3. **Linien-Performance-Modell**: Nach dem 2. beendeten Spiel (mindestens 10 Beispiele)

### Aktualisierung
- **Hauptmodell**: Nach jedem neuen beendeten Spiel (Online Learning)
- **Event-Modelle**: Werden neu trainiert, wenn neue beendete Spiele vorhanden sind
- **Linien-Performance-Modell**: Wird neu trainiert, wenn neue beendete Spiele vorhanden sind

### Vorhersage
- **Hauptmodell**: Wird immer verwendet (wenn trainiert)
- **Event-Modelle**: Werden verwendet, wenn trainiert, sonst Heuristik
- **Linien-Performance-Modell**: Wird nur in den ersten 5 Minuten verwendet

---

## 📁 Dateien und Persistenz

### Modell-Dateien
- `./ml/model.pkl` - Hauptmodell (Siegwahrscheinlichkeit)
- `./ml/next_event_model.pkl` - Event-Modell
- `./ml/next_event_player_model.pkl` - Event-Spieler-Modell
- `./ml/line_performance_model.pkl` - Linien-Performance-Modell

### Tracking-Dateien
- `./ml/trained_games.json` - Liste der bereits trainierten Spiel-IDs
- `./ml/predictions_history.json` - Historie aller Vorhersagen
- `./ml/accuracy_history.json` - Historie der Modell-Genauigkeit

### Feature-Engineering
- `./ml/feature_engineering.py` - Feature-Extraktion

---

## 🎯 Zusammenfassung

| Modell | Algorithmus | Aufgabe | Min. Spiele | Features | Ausgabe |
|--------|------------|---------|-------------|----------|---------|
| **Hauptmodell** | SGDClassifier | Siegwahrscheinlichkeit | 1 | 15 | Wahrscheinlichkeit (0-1) |
| **Event-Modell** | RandomForestClassifier | Nächstes Event | 2 | 6 | Event-Typ |
| **Event-Spieler-Modell** | RandomForestClassifier | Welcher Spieler | 2 | 6 | Spieler-ID |
| **Linien-Performance** | RandomForestRegressor | Plus/Minus am Anfang | 2 | 9 | Plus/Minus (kontinuierlich) |

---

## ✅ Status

Alle Modelle sind **vollständig implementiert** und **funktionsfähig**. Die Dokumentation entspricht der aktuellen Implementierung in `prediction_model.py`.
