# Implementierung: ML-Modell Erweiterungen

## ✅ Implementierte Features

### 1. Bug-Fix: Score-Diff Berechnung
- **Problem**: `calculate_score_diff` berechnete nur eigene Tore, nicht die Differenz
- **Lösung**: Funktion korrigiert, berechnet jetzt `eigene Tore - Gegner Tore`
- **Alle `extract_features` Aufrufe** aktualisiert, um `player_ids_set` zu übergeben
- **Debug-Ausgaben** hinzugefügt für besseres Debugging

### 2. Event-Modell erweitert: Spieler-Vorhersage
- **Neues Modell**: `next_event_player_model` (RandomForestClassifier)
- **Vorhersagt**: 
  - Event-Typ: "goal_own", "goal_opponent", "penalty_own"
  - **Spieler-ID** für Tore (goal_own)
  - **Spieler-ID** für Strafen (penalty_own)
  - **Assist-Spieler-ID** für Tore (falls vorhanden)
- **Training**: Trainiert automatisch ab 10 Beispielen
- **Fallback**: Heuristik basierend auf historischen Daten, falls ML-Modell nicht verfügbar

### 3. Genauigkeits-Tracking
- **Neue Funktion**: `calculate_accuracy()`
- **Metriken**:
  - Accuracy (Gesamtgenauigkeit)
  - Precision (Genauigkeit der Sieg-Vorhersagen)
  - Recall (Abdeckung der tatsächlichen Siege)
  - F1-Score
  - True/False Positives/Negatives
- **Speicherung**: `accuracy_history.json` (letzte 100 Einträge)

### 4. Live-Updates nach Events
- **Neue Funktion**: `update_after_event()`
- **Trigger**: Wird nach jedem Event über WebSocket-Trigger aufgerufen
- **Funktionsweise**:
  - Extrahiert Features aus aktuellem Spielzustand
  - Aktualisiert Modell mit `partial_fit()` (Online Learning)
  - Verwendet Score-Diff als Proxy-Label für schnelles Lernen
- **Nur bei laufenden Spielen**: Wird nur bei `status == "running"` ausgeführt

### 5. Linien-Performance ML-Modell
- **Neues Modell**: `line_performance_model` (RandomForestRegressor)
- **Vorhersagt**: Plus/Minus pro Linie am **Spielanfang** (erste 10 Minuten)
- **Training**: Trainiert automatisch ab 2 beendeten Spielen
- **Features**: Score-Diff, Zeit, Momentum, Linien-Nummer
- **Anzeige**: Zeigt Plus/Minus-Vorhersage am Anfang des Spiels

### 6. Vorhersagen ab Spiel 3
- **Geändert**: Von "ab Spiel 2" zu "ab Spiel 3"
- **Meldung**: "Vorhersagen werden ab dem dritten Spiel verfügbar sein"

---

## 📊 Modell-Architektur

### Hauptmodell (Sieg/Niederlage)
- **Algorithmus**: SGDClassifier mit log_loss
- **Online Learning**: `partial_fit()` nach jedem beendeten Spiel
- **Features**: 15 Features (Score-Diff, Zeit, Momentum, etc.)
- **Debug**: Zeigt `predict_proba` Werte in Konsole

### Event-Modell (Nächstes Event)
- **Algorithmus**: RandomForestClassifier (50 Bäume)
- **Vorhersagt**: Event-Typ + Spieler-ID
- **Training**: Ab 2 beendeten Spielen, mindestens 10 Beispiele

### Event-Spieler-Modell
- **Algorithmus**: RandomForestClassifier (50 Bäume)
- **Vorhersagt**: Spieler-ID für Tore und Strafen
- **Training**: Ab 10 Beispielen (goal_own oder penalty_own)

### Linien-Performance-Modell
- **Algorithmus**: RandomForestRegressor (50 Bäume)
- **Vorhersagt**: Plus/Minus pro Linie am Anfang (erste 10 Minuten)
- **Training**: Ab 2 beendeten Spielen, mindestens 10 Beispiele

---

## 🔄 Live-Update Mechanismus

1. **Event wird erstellt** → WebSocket sendet Nachricht
2. **WebSocket-Trigger** → `update_predictions` Callback wird getriggert
3. **Live-Update** → `update_after_event()` wird aufgerufen
4. **Modell-Update** → `partial_fit()` mit aktuellem Spielzustand
5. **Neue Vorhersage** → Modell macht Vorhersage mit aktualisiertem Wissen

---

## 📁 Dateien

### Modell-Dateien
- `ml_model.pkl`: Hauptmodell + Scaler
- `next_event_model.pkl`: Event-Modell + LabelEncoder
- `next_event_player_model.pkl`: Event-Spieler-Modell + LabelEncoder
- `line_performance_model.pkl`: Linien-Performance-Modell
- `predictions_history.json`: Vorhersage-Historie
- `trained_games.json`: Liste der trainierten Spiel-IDs
- `accuracy_history.json`: Genauigkeits-Historie

---

## 🎯 Nächste Schritte

1. **Testen**: Alle Spiele löschen, neue Spiele erstellen
2. **Ab Spiel 3**: Vorhersagen sollten angezeigt werden
3. **Live-Updates**: Nach jedem Event sollte Modell aktualisiert werden
4. **Genauigkeit**: Nach mehreren Spielen Genauigkeits-Metriken prüfen
5. **Debug-Ausgaben**: Konsole prüfen für Debug-Informationen

---

## ⚠️ Wichtige Hinweise

- **Score-Diff Bug**: Sollte jetzt behoben sein - Debug-Ausgaben zeigen die Werte
- **Vorhersagen ab Spiel 3**: Erste 2 Spiele zeigen keine Vorhersagen
- **Live-Updates**: Nur bei laufenden Spielen aktiv
- **Linien-Performance**: Wird nur am Anfang (erste 10 Minuten) vorhergesagt

