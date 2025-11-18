# ML-Modell Analyse und Erklärung

## Übersicht

Das System verwendet **Online Learning** mit mehreren ML-Modellen für verschiedene Vorhersagen:

1. **Hauptmodell (Sieg/Niederlage)**: SGDClassifier mit log_loss
2. **Event-Modell (Nächstes Event)**: RandomForestClassifier
3. **Linien-Performance**: Historische Rate-basierte Vorhersage

---

## 1. Hauptmodell: Sieg/Niederlage Vorhersage

### Algorithmus
- **SGDClassifier** mit `loss='log_loss'` (Logistische Regression)
- **Online Learning** mit `partial_fit()` - lernt kontinuierlich aus neuen Daten
- **StandardScaler** für Feature-Normalisierung

### Features (15 Features)
```python
- current_score_diff: Aktuelle Tordifferenz
- time_elapsed: Verstrichene Zeit (0.0-1.0)
- time_remaining: Verbleibende Zeit (0.0-1.0)
- shots_on_goal: Torschüsse
- assists: Assists
- penalties: Strafen
- bully_won: Gewonnene Bullys
- bully_lost: Verlorene Bullys
- powerplay_opportunities: Powerplay-Gelegenheiten
- boxplay_opportunities: Boxplay-Gelegenheiten
- total_plus: Gesamt Plus-Events
- total_minus: Gesamt Minus-Events
- plus_minus_diff: Plus/Minus Differenz
- momentum: Momentum (basierend auf letzten Events)
- player_performance: Durchschnittliche Spieler-Performance
```

### Training
- **Initiales Training**: Beim ersten Spiel (mindestens 1 beendetes Spiel)
- **Online Updates**: Nach jedem beendeten Spiel mit `partial_fit()`
- **Label**: 1 = Sieg, 0 = Niederlage/Unentschieden

### Vorhersage
- Gibt **Siegwahrscheinlichkeit** in Prozent zurück (0-100%)
- Verwendet `predict_proba()` für Wahrscheinlichkeiten

---

## 2. Event-Modell: Nächstes Event Vorhersage

### Algorithmus
- **RandomForestClassifier** mit 50 Bäumen
- **LabelEncoder** für Event-Typen: "goal_own", "goal_opponent", "penalty_own"

### Features (6 Features)
```python
- current_score_diff: Aktuelle Tordifferenz
- time_elapsed: Verstrichene Zeit
- momentum: Momentum
- plus_minus_diff: Plus/Minus Differenz
- own_goals_count: Anzahl eigener Tore
- opponent_goals_count: Anzahl Gegner-Tore
```

### Training
- **Mindestens 2 beendete Spiele** erforderlich
- **Mindestens 10 Trainingsbeispiele** pro Event-Typ
- Trainiert auf **jedes Event-Paar** (vorheriges Event → nächstes Event)

### Vorhersage
- Gibt Event-Typ zurück: "goal_own", "goal_opponent", "penalty_own"
- Bestimmt auch **Spieler-ID** und **Assist-Spieler-ID** basierend auf historischen Daten

---

## 3. Linien-Performance Vorhersage

### Algorithmus
- **Historische Rate-basierte Vorhersage** (kein ML-Modell aktuell)
- Berechnet Tore-Rate pro Linie aus vergangenen Spielen

### Berechnung
1. **Bisherige Performance**: Zählt Tore/Assists/Strafen pro Linie im aktuellen Spiel
2. **Historische Rate**: Berechnet durchschnittliche Tore-Rate pro Linie aus allen beendeten Spielen
3. **Projektion**: `Vorhersage = Rate * verbleibende_Spielzeit`

### Features (8 Features pro Linie)
```python
- current_score_diff: Aktuelle Tordifferenz
- time_elapsed: Verstrichene Zeit
- time_remaining: Verbleibende Zeit
- goals_for: Bisherige Tore dieser Linie
- goals_against: Bisherige Gegner-Tore
- plus_minus: Plus/Minus dieser Linie
- momentum: Momentum
- line_number: Linien-Nummer (1, 2, 3)
```

---

## Online Learning Mechanismus

### Wie funktioniert es?

1. **Beim ersten Spiel**:
   - Modell wird initial trainiert
   - Spiel-ID wird in `trained_games.json` gespeichert

2. **Bei jedem neuen beendeten Spiel**:
   - System prüft, ob Spiel bereits trainiert wurde
   - Wenn nicht: Modell wird mit `partial_fit()` aktualisiert
   - Spiel-ID wird als trainiert markiert

3. **Kontinuierliches Lernen**:
   - Modell lernt aus **allen** Ergebnissen (nicht nur Fehlern)
   - Vorhersage-Historie wird gespeichert
   - Bei jedem neuen Ergebnis wird Modell aktualisiert

### Vorteile
- ✅ Lernt kontinuierlich aus neuen Daten
- ✅ Keine Retrainierung aller Daten nötig
- ✅ Passt sich schnell an neue Muster an
- ✅ Speichert Trainings-Status (verhindert doppeltes Training)

### Nachteile
- ⚠️ Kann bei sehr wenigen Daten ungenau sein
- ⚠️ Benötigt mindestens 1 Spiel für Hauptmodell, 2 für Event-Modell

---

## Dateien und Speicherung

### Modell-Dateien
- `ml_model.pkl`: Hauptmodell + Scaler
- `next_event_model.pkl`: Event-Modell + LabelEncoder
- `predictions_history.json`: Vorhersage-Historie
- `trained_games.json`: Liste der trainierten Spiel-IDs

### Speicherort
- Standard: `dashboard_liveticker/ml/models/`

---

## Fragen zum Modell

### 1. Soll das Hauptmodell weiterhin nur Sieg/Niederlage vorhersagen?
   - Aktuell: Binäre Klassifikation (Sieg = 1, Niederlage/Unentschieden = 0)
   - Alternative: 3 Klassen (Sieg, Niederlage, Unentschieden)?

### 2. Soll das Event-Modell erweitert werden?
   - Aktuell: Nur "goal_own", "goal_opponent", "penalty_own"
   - Sollen weitere Events vorhergesagt werden (z.B. Assist, Bully)?

### 3. Soll die Linien-Performance mit ML trainiert werden?
   - Aktuell: Nur historische Rate-basierte Vorhersage
   - Alternative: RandomForest oder Neural Network für bessere Genauigkeit?

### 4. Sollen Features erweitert werden?
   - Aktuell: 15 Features für Hauptmodell
   - Mögliche Erweiterungen: Gegner-Stärke, Spieler-Verfügbarkeit, etc.

### 5. Soll die Vorhersage-Genauigkeit getrackt werden?
   - Aktuell: Keine explizite Genauigkeits-Messung
   - Alternative: Accuracy, Precision, Recall Tracking?

### 6. Soll das Modell auch während des Spiels aktualisiert werden?
   - Aktuell: Nur nach beendeten Spielen
   - Alternative: Live-Updates während des Spiels?

---

## Empfehlungen

1. **Für bessere Genauigkeit**: Mehr Spiele sammeln (mindestens 10-20)
2. **Für Event-Vorhersage**: Mehr Trainingsdaten pro Event-Typ sammeln
3. **Für Linien-Performance**: ML-Modell implementieren statt nur Rate-basiert
4. **Für Monitoring**: Genauigkeits-Tracking hinzufügen

