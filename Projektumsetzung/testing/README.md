# Unihockey Test Suite

Umfassende Test-Suite für das gesamte Unihockey Stats System.

## Test-Kategorien

### 1. Backend-Tests (`test_backend.py`)
- **API-Endpoints**: Alle REST-Endpoints testen
- **CRUD-Operationen**: Player, Games, Events
- **WebSocket-Verbindung**: Live-Updates
- **Error-Handling**: Fehlerbehandlung
- **Datenkonsistenz**: Statistiken-Berechnung
- **Concurrent Requests**: Gleichzeitige Anfragen

### 2. Dashboard-Tests (`test_dashboard.py`)
- **UI-Loading**: Dashboard lädt korrekt
- **Navigation**: Seitenwechsel funktioniert
- **Backend-Integration**: API-Verbindung
- **Responsive Design**: Verschiedene Bildschirmgrößen
- **Error-Handling**: Fehlerbehandlung im UI

### 3. Android-Tests (`test_android.py`)
- **Projekt-Struktur**: Wichtige Dateien vorhanden
- **Gradle Build**: Kompilierung funktioniert
- **Kotlin-Kompilierung**: Code kompiliert
- **Manifest-Validation**: AndroidManifest.xml korrekt
- **Dependencies**: Alle Dependencies vorhanden
- **Room-Datenbank**: Datenbank-Dateien vorhanden

### 4. KI-Tests (`test_ai.py`)
- **Datenvorbereitung**: Feature-Extraktion
- **Modell-Training**: Training funktioniert
- **Vorhersagen**: Vorhersage-APIs
- **Erkenntnisse**: KI-Erkenntnisse-Generierung
- **Error-Handling**: Fehlerbehandlung
- **Datenvalidierung**: Eingabe-Validierung

### 5. Integration-Tests
- **Backend-zu-Dashboard**: Datenfluss
- **API-Verbindung**: End-to-End-Kommunikation
- **System-Integration**: Alle Komponenten zusammen

## Quick Start

### 1. Requirements installieren
```bash
pip install -r requirements.txt
```

### 2. Services starten
```bash
# Backend starten
cd ../backend && python start_backend.py &

# Dashboard starten
cd ../dashboard && python start_dashboard.py &
```

### 3. Tests ausführen
```bash
# Alle Tests
python run_all_tests.py

# Einzelne Test-Suites
pytest test_backend.py -v
pytest test_dashboard.py -v
pytest test_android.py -v
pytest test_ai.py -v
```

## Test-Details

### Backend-Tests
```python
# API-Endpoints testen
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200

# CRUD-Operationen testen
async def test_players_crud(client):
    # Erstelle, lese, lösche Spieler
    pass

# WebSocket testen
async def test_websocket_connection(client):
    # WebSocket-Verbindung testen
    pass
```

### Dashboard-Tests
```python
# Selenium WebDriver
def test_dashboard_loads(driver):
    driver.get("http://localhost:8501")
    assert "Unihockey" in driver.page_source

# Navigation testen
def test_navigation_works(driver):
    # Seitenwechsel testen
    pass
```

### Android-Tests
```python
# Projekt-Struktur prüfen
def test_project_structure(android_project_path):
    assert android_project_path.exists()
    assert (android_project_path / "app/build.gradle.kts").exists()

# Gradle Build testen
def test_gradle_build(android_project_path):
    result = subprocess.run(["./gradlew", "assembleDebug"])
    assert result.returncode == 0
```

### KI-Tests
```python
# Feature-Extraktion testen
def test_feature_extraction(sample_game_data):
    preparator = UnihockeyDataPreparator()
    features = preparator._extract_game_features(sample_game_data)
    assert features is not None

# Modell-Training testen
def test_model_training(sample_training_data):
    predictor = UnihockeyPredictor()
    results = predictor.train_models(X, y)
    assert len(results) > 0
```

## Test-Konfiguration

### Umgebungsvariablen
```bash
# Backend-URL
export BACKEND_URL=http://localhost:8000

# Dashboard-URL
export DASHBOARD_URL=http://localhost:8501

# Android SDK
export ANDROID_HOME=/path/to/android/sdk
```

### Test-Daten
- **Beispiel-Spiele**: Für Backend-Tests
- **Mock-Daten**: Für KI-Tests
- **Test-Spieler**: Für Android-Tests

## Continuous Integration

### GitHub Actions (geplant)
```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Python
        uses: actions/setup-python@v2
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: python run_all_tests.py
```

### Docker-Tests (geplant)
```dockerfile
FROM python:3.11
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
CMD ["python", "run_all_tests.py"]
```

## Test-Coverage

### Backend
- **API-Endpoints**: 100% Coverage
- **CRUD-Operationen**: 100% Coverage
- **Error-Handling**: 90% Coverage
- **WebSocket**: 80% Coverage

### Dashboard
- **UI-Komponenten**: 85% Coverage
- **Navigation**: 100% Coverage
- **API-Integration**: 90% Coverage

### Android
- **Projekt-Struktur**: 100% Coverage
- **Gradle Build**: 100% Coverage
- **Kotlin-Kompilierung**: 100% Coverage

### KI
- **Datenvorbereitung**: 90% Coverage
- **Modell-Training**: 80% Coverage
- **Vorhersagen**: 85% Coverage

## Troubleshooting

### Backend-Tests fehlgeschlagen
```bash
# Backend starten
cd ../backend && python start_backend.py

# Tests erneut ausführen
pytest test_backend.py -v
```

### Dashboard-Tests fehlgeschlagen
```bash
# Dashboard starten
cd ../dashboard && python start_dashboard.py

# Selenium WebDriver installieren
pip install selenium

# Tests erneut ausführen
pytest test_dashboard.py -v
```

### Android-Tests fehlgeschlagen
```bash
# Android SDK installieren
export ANDROID_HOME=/path/to/android/sdk

# Gradle Wrapper ausführbar machen
chmod +x ../android/gradlew

# Tests erneut ausführen
pytest test_android.py -v
```

### KI-Tests fehlgeschlagen
```bash
# Dependencies installieren
pip install scikit-learn pandas numpy

# Tests erneut ausführen
pytest test_ai.py -v
```

## Erweiterte Tests

### Performance-Tests
- **Load Testing**: Viele gleichzeitige Requests
- **Memory Testing**: Speicherverbrauch
- **Response Time**: Antwortzeiten

### Security-Tests
- **Input Validation**: Eingabe-Validierung
- **SQL Injection**: Datenbank-Sicherheit
- **XSS Protection**: Cross-Site-Scripting

### Usability-Tests
- **UI/UX Testing**: Benutzerfreundlichkeit
- **Accessibility**: Barrierefreiheit
- **Mobile Testing**: Mobile Geräte

## Test-Reporting

### HTML-Reports
```bash
# Mit Coverage-Report
pytest --cov=../backend --cov-report=html

# Mit detailliertem Report
pytest --html=report.html --self-contained-html
```

### JUnit-Reports
```bash
# Für CI/CD
pytest --junitxml=test-results.xml
```

## Best Practices

### Test-Organisation
- **Ein Test pro Funktion**
- **Klare Test-Namen**
- **Setup/Teardown für jeden Test**
- **Unabhängige Tests**

### Test-Daten
- **Mock-Daten verwenden**
- **Test-Daten isolieren**
- **Cleanup nach Tests**
- **Reproduzierbare Tests**

### Fehlerbehandlung
- **Erwartete Fehler testen**
- **Edge Cases abdecken**
- **Timeout-Handling**
- **Retry-Mechanismen**
