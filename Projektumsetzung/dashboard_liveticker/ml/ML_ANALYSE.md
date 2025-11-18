# ML-Implementierung Analyse

## Übersicht
Das ML-System verwendet **Online Learning** mit einem **SGDClassifier** (Stochastic Gradient Descent) für binäre Klassifikation (Sieg vs. Niederlage/Unentschieden).

## Architektur

### 1. Feature Engineering (`feature_engineering.py`)
**Extrahierte Features:**
- `current_score_diff`: Aktueller Tordifferenz
- `time_elapsed`: Verstrichene Spielzeit (normalisiert 0-1)
- `time_remaining`: Verbleibende Spielzeit (normalisiert 0-1)
- `shots_on_goal`: Anzahl Tore
- `assists`: Anzahl Assists
- `penalties`: Anzahl Strafen
- `bully_won` / `bully_lost`: Bully-Statistiken
- `powerplay_opportunities` / `boxplay_opportunities`: Powerplay/Boxplay Gelegenheiten
- `total_plus` / `total_minus` / `plus_minus_diff`: Plus/Minus Statistiken
- `momentum`: Momentum der letzten 5 Minuten (gewichtete Events)
- `player_performance`: Durchschnittliche Spieler-Performance

**Bewertung:** ✅ Gute Feature-Auswahl, deckt wichtige Aspekte ab.

### 2. Modell-Training (`prediction_model.py`)

#### Initiales Training (`_train_model`)
- **Methode:** Trainiert mit allen beendeten Spielen
- **Label:** 1 = Sieg, 0 = Niederlage/Unentschieden
- **Problem:** ⚠️ Unentschieden wird wie Niederlage behandelt (könnte verbessert werden)
- **Feature-Skalierung:** StandardScaler (wichtig für SGD)
- **Modell:** SGDClassifier mit `log_loss` (logistische Regression)

**Bewertung:** ✅ Grundsätzlich korrekt, aber:
- ⚠️ Unentschieden sollte separat behandelt werden (3 Klassen: Sieg/Unentschieden/Niederlage)
- ⚠️ `current_time: 3600` ist hardcoded für Training - sollte variabel sein

#### Online Learning (`_update_model_from_predictions`)
- **Methode:** Lerne nur aus **falschen Vorhersagen**
- **Logik:** Wenn Vorhersage ≠ tatsächliches Ergebnis → Training
- **Problem:** ⚠️ **KRITISCHER FEHLER** - Lernen nur aus Fehlern ist problematisch:
  1. **Class Imbalance:** Falsche Vorhersagen sind selten → wenig Training
  2. **Overfitting:** Modell fokussiert sich zu sehr auf Fehler
  3. **Fehlende Bestätigung:** Korrekte Vorhersagen werden nicht verstärkt

**Bewertung:** ❌ **NICHT OPTIMAL** - Sollte aus ALLEN Ergebnissen lernen, nicht nur Fehlern

#### Vorhersage (`predict`)
- Extrahiert Features aus aktuellem Spielstand
- Skaliert Features mit StandardScaler
- Nutzt `predict_proba` für Wahrscheinlichkeiten
- **Erweiterte Vorhersagen:** Nächstes Event, Linien-Performance (heuristisch)

**Bewertung:** ✅ Korrekt implementiert

### 3. Erweiterte Vorhersagen

#### Nächstes Event (`_predict_next_event`)
- **Methode:** Heuristisch basierend auf:
  - Aktuellem Spielstand (führend → Gegner-Tor wahrscheinlicher)
  - Besten Torschützen/Assistgebern
- **Problem:** ⚠️ Sehr einfach, keine ML-basierte Vorhersage

**Bewertung:** ⚠️ Funktioniert, aber könnte mit ML verbessert werden

#### Linien-Performance (`_predict_line_performance`)
- **Methode:** Analysiert historische Events pro Linie
- **Problem:** ⚠️ Keine echte Vorhersage, nur historische Analyse

**Bewertung:** ⚠️ Funktioniert, aber ist eher Statistik als Vorhersage

## Probleme und Verbesserungsvorschläge

### ✅ BEHOBEN: Online Learning Logik
**Vorher:** Lernen nur aus falschen Vorhersagen
```python
if actual_result != predicted_result:
    # Nur dann lernen
```

**Jetzt:** Lernen aus ALLEN Ergebnissen ✅
```python
# Immer lernen, unabhängig von Vorhersage
new_data.append((feature_vector, actual_result))
```

**Grund:** 
- SGDClassifier profitiert von kontinuierlichem Lernen
- Alte Methode führte zu wenig Training
- Modell wird jetzt kontinuierlich besser

### ⚠️ Unentschieden-Behandlung
**Aktuell:** Unentschieden = 0 (wie Niederlage)
**Besser:** 3-Klassen-Klassifikation oder separate Behandlung

### ⚠️ Feature Engineering
- `time_elapsed` wird für Training hardcoded auf 3600 gesetzt
- Sollte verschiedene Zeitpunkte während des Spiels berücksichtigen

### ✅ VERBESSERT: Erweiterte Vorhersagen

#### Nächstes Event (`_predict_next_event`)
**Vorher:** 
- Zeigte "Unbekannt" wenn keine Tore gefallen waren
- Keine Fallback-Logik

**Jetzt:** ✅
- Fallback auf Plus/Minus-Statistik wenn keine Tore
- Fallback auf ersten verfügbaren Spieler
- Bessere Spieler-Namen-Handhabung (int/string Konvertierung)

#### Linien-Performance (`_predict_line_performance`)
**Vorher:** 
- Zeigte nur historische Daten (0 wenn Spiel gerade startet)
- Keine echte Vorhersage

**Jetzt:** ✅
- Berechnet Rate pro Minute basierend auf bisheriger Performance
- Projiziert auf verbleibende Spielzeit
- Berücksichtigt Plus/Minus am Spielanfang
- Echte Vorhersage, nicht nur Statistik

## Zusammenfassung

**Was funktioniert gut:**
- ✅ Feature-Auswahl ist sinnvoll
- ✅ StandardScaler für Feature-Skalierung
- ✅ SGDClassifier für Online Learning geeignet
- ✅ Modell-Persistenz (Speichern/Laden)

**Was verbessert werden sollte:**
- ❌ **KRITISCH:** Online Learning sollte aus ALLEN Ergebnissen lernen, nicht nur Fehlern
- ⚠️ Unentschieden separat behandeln
- ⚠️ Erweiterte Vorhersagen mit ML statt Heuristik
- ⚠️ Feature Engineering für verschiedene Spielzeitpunkte

## Durchgeführte Verbesserungen ✅

1. **Online Learning korrigiert:** ✅
   - Lernen jetzt aus ALLEN Ergebnissen, nicht nur Fehlern
   - Kontinuierliches Training für bessere Vorhersagen

2. **Erweiterte Vorhersagen verbessert:** ✅
   - Nächstes Event: Bessere Fallback-Logik, keine "Unbekannt" mehr
   - Linien-Performance: Echte Vorhersage basierend auf Rate pro Minute
   - Spieler-Namen: Bessere Handhabung verschiedener ID-Formate

## Weitere mögliche Verbesserungen

1. **3-Klassen-Klassifikation:**
   - Sieg (1), Unentschieden (0.5), Niederlage (0)
   - Oder separate Modelle für Sieg/Unentschieden

2. **Erweiterte Vorhersagen mit ML:**
   - Separates Modell für nächstes Event (Multi-Klassen)
   - Regressionsmodell für Linien-Performance (statt Heuristik)

3. **Feature Engineering:**
   - Berücksichtige verschiedene Spielzeitpunkte im Training
   - Mehr historische Features (letzte 3 Spiele, etc.)

