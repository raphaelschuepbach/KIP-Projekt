# Unihockey KI-Module

KI-basierte Vorhersagen für Unihockey-Statistiken.

## Features

- **Spielausgang-Vorhersagen** - Wer gewinnt das Spiel?
- **Tore-Vorhersagen** - Wie viele Tore werden erzielt?
- **Spieler-Performance** - Individuelle Leistungsvorhersagen
- **KI-Erkenntnisse** - Automatische Analyse der Spiel-Daten

## Modelle

### Klassifikation (Spielausgang)
- **Random Forest** - Ensemble-Methode für robuste Vorhersagen
- **Logistic Regression** - Lineares Modell für interpretierbare Ergebnisse
- **SVM** - Support Vector Machine für komplexe Muster

### Regression (Tore)
- **Random Forest Regressor** - Ensemble-Methode für kontinuierliche Werte
- **Linear Regression** - Einfaches lineares Modell
- **SVR** - Support Vector Regression

## Quick Start

### 1. Requirements installieren
```bash
pip install -r requirements.txt
```

### 2. Modelle trainieren
```bash
python train_models.py
```

### 3. Vorhersagen machen
```bash
python predict.py <game_id>
```

## Verwendung

### Training
```python
from data_preparation import UnihockeyDataPreparator
from models import UnihockeyPredictor
from api_integration import UnihockeyAIIntegration

# API-Integration
api = UnihockeyAIIntegration()

# Trainingsdaten laden
training_data = api.get_training_data()

# Daten vorbereiten
preparator = UnihockeyDataPreparator()
X, y = preparator.prepare_training_data(training_data)

# Modelle trainieren
predictor = UnihockeyPredictor()
results = predictor.train_models(X, y)
```

### Vorhersagen
```python
# Spiel-Daten laden
game_data = api.get_game_for_prediction(game_id)

# Daten vorbereiten
X = preparator.prepare_prediction_data(game_data)

# Vorhersagen machen
outcome_predictions = predictor.predict_game_outcome(X)
goals_predictions = predictor.predict_goals(X)
insights = predictor.generate_insights(game_data)
```

## Features

### Spielausgang-Vorhersagen
- **Input**: Event-Statistiken, Spieler-Daten, Zeit-Features
- **Output**: Sieg/Niederlage mit Confidence-Score
- **Modelle**: Random Forest, Logistic Regression, SVM

### Tore-Vorhersagen
- **Input**: Event-Häufigkeit, Spieler-Performance
- **Output**: Anzahl erwarteter Tore
- **Modelle**: Random Forest Regressor, Linear Regression, SVR

### Spieler-Performance
- **Input**: Historische Daten, Spiel-Kontext
- **Output**: Vorhersage für Tore, Assists, Plus/Minus
- **Methode**: Vereinfachte Heuristik (erweiterbar)

### KI-Erkenntnisse
- **Event-Analyse**: Häufigkeit und Timing von Events
- **Spieler-Analyse**: Top-Performer und Trends
- **Spiel-Phasen**: Stärken in verschiedenen Spielabschnitten

## Daten-Features

### Grundlegende Features
- Anzahl Spieler
- Event-Typen (Tore, Assists, Strafen, etc.)
- Zeit-basierte Features (Frühe/Späte Events)

### Spieler-Features
- Gesamt-Tore, Assists, Plus/Minus
- Bully-Performance
- Powerplay/Boxplay-Statistiken

### Zeit-Features
- Maximale Spielzeit
- Durchschnittliche Event-Zeit
- Events pro Spielphase

## Modell-Metriken

### Klassifikation
- **Accuracy**: Anteil korrekter Vorhersagen
- **Classification Report**: Precision, Recall, F1-Score

### Regression
- **MSE**: Mean Squared Error
- **R² Score**: Bestimmtheitsmaß

## Integration

### Backend-Integration
- Lädt Daten über REST API
- Unterstützt WebSocket für Live-Updates
- Speichert Vorhersagen für Dashboard

### Dashboard-Integration
- Zeigt Vorhersagen in Echtzeit
- Visualisiert KI-Erkenntnisse
- Exportiert Ergebnisse

## Erweiterte Features

### Ensemble-Methoden
- Kombiniert mehrere Modelle für robustere Vorhersagen
- Gewichtete Vorhersagen basierend auf Modell-Performance

### Feature Engineering
- Automatische Feature-Extraktion
- Zeit-basierte Features
- Spieler-spezifische Metriken

### Model Validation
- Cross-Validation für robuste Metriken
- Train/Test-Split für unabhängige Bewertung
- Hyperparameter-Tuning (geplant)

## Troubleshooting

### Keine Trainingsdaten
- Stellen Sie sicher, dass das Backend läuft
- Erstellen Sie Spiele und Events über das Backend
- Überprüfen Sie die Backend-URL in der config.py

### Modell-Training fehlgeschlagen
- Überprüfen Sie die Datenqualität
- Stellen Sie sicher, dass genügend Daten vorhanden sind
- Überprüfen Sie die Feature-Extraktion

### Vorhersagen ungenau
- Trainieren Sie mit mehr Daten
- Experimentieren Sie mit verschiedenen Features
- Verwenden Sie Ensemble-Methoden
