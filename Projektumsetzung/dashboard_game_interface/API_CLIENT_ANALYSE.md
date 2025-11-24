# API Client Analyse: REST API Kommunikation

Diese Dokumentation beschreibt den API Client für die REST API Kommunikation mit dem Backend.

---

## 📋 Übersicht

Der **API Client** ist eine Wrapper-Klasse für HTTP-Requests zum Backend.

**Verwendung**: In beiden Dashboards (Game Interface und Liveticker)  
**Bibliothek**: `requests`

---

## 🔧 Funktionsweise

### Initialisierung

```python
class ApiClient:
    def __init__(self, base_url: str = None):
        self.base_url = base_url or settings.BACKEND_URL
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json"
        })
```

**Konfiguration**:
- **Base URL**: Aus `config.py` oder Parameter
- **Session**: Wiederverwendbare HTTP-Session
- **Headers**: JSON-Content-Type

---

## 📡 Methoden

### Players

#### `get_players()`
- **Endpoint**: `GET /api/players`
- **Rückgabe**: Liste aller Spieler
- **Verwendung**: Lädt Spieler für Dropdowns

#### `get_player(player_id)`
- **Endpoint**: `GET /api/players/{player_id}`
- **Rückgabe**: Einzelner Spieler
- **Verwendung**: Lädt Spieler-Details

#### `create_player(player_data)`
- **Endpoint**: `POST /api/players`
- **Rückgabe**: Erstellter Spieler
- **Verwendung**: Erstellt neuen Spieler

### Games

#### `get_games(status=None)`
- **Endpoint**: `GET /api/games?status={status}`
- **Rückgabe**: Liste aller Spiele (optional gefiltert)
- **Verwendung**: Lädt Spiele für Auswahl

#### `get_game(game_id)`
- **Endpoint**: `GET /api/games/{game_id}`
- **Rückgabe**: Spiel mit Details (inkl. Spieler)
- **Verwendung**: Lädt Spiel-Details

#### `create_game(game_setup)`
- **Endpoint**: `POST /api/games`
- **Rückgabe**: Erstelltes Spiel
- **Verwendung**: Erstellt neues Spiel

#### `update_game_status(game_id, status)`
- **Endpoint**: `PUT /api/games/{game_id}/status`
- **Rückgabe**: Aktualisiertes Spiel
- **Verwendung**: Ändert Spiel-Status

#### `delete_game(game_id)`
- **Endpoint**: `DELETE /api/games/{game_id}`
- **Rückgabe**: Erfolg/Fehler
- **Verwendung**: Löscht Spiel

### Events

#### `create_event(event_data)`
- **Endpoint**: `POST /api/events`
- **Rückgabe**: Erstelltes Event
- **Verwendung**: Erstellt neues Event

#### `get_game_events(game_id)`
- **Endpoint**: `GET /api/events/games/{game_id}`
- **Rückgabe**: Liste aller Events eines Spiels
- **Verwendung**: Lädt Events für Anzeige

#### `undo_latest_event(game_id)`
- **Endpoint**: `POST /api/events/games/{game_id}/undo`
- **Rückgabe**: Gelöschtes Event
- **Verwendung**: Macht letztes Event rückgängig

#### `get_statistics(game_id)`
- **Endpoint**: `GET /api/events/games/{game_id}/statistics`
- **Rückgabe**: Berechnete Statistiken
- **Verwendung**: Lädt Statistiken für Anzeige

### Health Check

#### `health_check()`
- **Endpoint**: `GET /health`
- **Rückgabe**: `{"status": "healthy"}`
- **Verwendung**: Prüft Backend-Verfügbarkeit

---

## 🔄 Request-Handling

### `_request(method, endpoint, **kwargs)`

**Prozess**:
1. Erstellt vollständige URL
2. Führt HTTP-Request aus
3. Prüft Status-Code (`raise_for_status()`)
4. Parst JSON-Response
5. Gibt Ergebnis zurück

**Fehlerbehandlung**:
```python
try:
    response = self.session.request(method, url, **kwargs)
    response.raise_for_status()
    return response.json() if response.content else {}
except requests.exceptions.RequestException as e:
    raise Exception(f"API-Request fehlgeschlagen: {e}")
```

**Debug-Ausgaben**: (nur im Game Interface)
- Loggt Request-URL
- Loggt Response-Status
- Loggt Fehler-Details

---

## ⚠️ Fehlerbehandlung

### Verbindungsfehler
- Werden als Exception geworfen
- Müssen vom Aufrufer behandelt werden
- Fallback auf lokale DB (im Game Interface)

### HTTP-Fehler
- `raise_for_status()` wirft Exception bei 4xx/5xx
- Fehler-Details werden in Exception enthalten
- Status-Code und Response-Text werden geloggt

### JSON-Parsing-Fehler
- Werden abgefangen
- Leeres Dictionary wird zurückgegeben

---

## 🔐 Konfiguration

### Base URL
- **Standard**: `http://localhost:8000`
- **Konfigurierbar**: Via `.env` Datei (`BACKEND_URL`)
- **Anpassbar**: Via Parameter im Constructor

### Timeout
- **Standard**: Kein explizites Timeout
- **Empfehlung**: Könnte hinzugefügt werden (z.B. 5 Sekunden)

---

## ✅ Zusammenfassung

Der API Client bietet:
- ✅ Einfache REST API Kommunikation
- ✅ Wiederverwendbare Session
- ✅ Fehlerbehandlung
- ✅ JSON-Automatik
- ✅ Konfigurierbare Base URL

**Wichtig**: Wird in beiden Dashboards verwendet, ist aber identisch implementiert.

