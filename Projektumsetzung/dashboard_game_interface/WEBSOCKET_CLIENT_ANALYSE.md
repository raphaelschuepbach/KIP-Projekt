# WebSocket Client Analyse: Echtzeit-Updates

Diese Dokumentation beschreibt den WebSocket Client für Echtzeit-Updates vom Backend.

---

## 📋 Übersicht

Der **WebSocket Client** empfängt Live-Updates vom Backend über WebSocket-Verbindungen.

**Verwendung**: In beiden Dashboards (Game Interface und Liveticker)  
**Bibliothek**: `websockets` (asyncio)

---

## 🔧 Funktionsweise

### Initialisierung

```python
class WebSocketClient:
    def __init__(self, game_id: int, callback: Callable = None):
        self.game_id = game_id
        self.callback = callback
        self.ws_url = f"{config_settings.WS_URL}/ws/games/{game_id}"
        self.websocket = None
        self.is_connected = False
        self.thread = None
        self.loop = None
```

**Parameter**:
- `game_id`: Spiel-ID für Verbindung
- `callback`: Funktion, die bei Nachrichten aufgerufen wird

**URL-Format**: `ws://localhost:8000/ws/games/{game_id}`

---

## 🔄 Verbindungs-Prozess

### `connect()`

**Prozess**:
1. Prüft, ob bereits verbunden
2. Startet Thread für asyncio-Loop
3. Thread läuft als Daemon (wird automatisch beendet)

**Threading**:
```python
self.thread = threading.Thread(target=self._run_async, daemon=True)
self.thread.start()
```

### `_run_async()`

**Prozess**:
1. Erstellt neue asyncio-Event-Loop
2. Setzt als aktuelle Loop
3. Führt `_connect()` aus

**Wichtig**: Läuft in separatem Thread, da Dash synchron ist

### `_connect()`

**Prozess**:
1. Verbindet sich mit WebSocket-URL
2. Setzt `is_connected = True`
3. Startet Ping-Loop (separater Task)
4. Hört auf Nachrichten
5. Ruft Callback bei jeder Nachricht auf

**Nachrichten-Loop**:
```python
async for message in websocket:
    try:
        data = json.loads(message)
        if self.callback:
            self.callback(data)
    except json.JSONDecodeError:
        pass
```

---

## 📨 Nachrichten-Handling

### Nachrichten-Typen

#### `event_created`
```json
{
    "type": "event_created",
    "event": {...},
    "statistics": {...}
}
```

**Verwendung**: Aktualisiert Event-Liste und Statistiken

#### `event_deleted`
```json
{
    "type": "event_deleted",
    "event": {...},
    "statistics": {...}
}
```

**Verwendung**: Entfernt Event aus Liste

#### `game_status_changed`
```json
{
    "type": "game_status_changed",
    "game": {...}
}
```

**Verwendung**: Aktualisiert Spiel-Status

### Callback-Funktion

**Signatur**:
```python
def callback(data: dict):
    # Verarbeitet Nachricht
    pass
```

**Verwendung**: Wird vom Dashboard bereitgestellt

---

## 🔌 Ping/Pong

### `_ping_loop()`

**Zweck**: Hält Verbindung aktiv

**Prozess**:
1. Sendet alle 30 Sekunden Ping-Nachricht
2. Verhindert Timeout
3. Läuft parallel zur Nachrichten-Loop

**Nachricht**:
```json
{"type": "ping"}
```

---

## 🔌 Trennung

### `disconnect()`

**Prozess**:
1. Setzt `is_connected = False`
2. Schließt WebSocket-Verbindung
3. Beendet Thread

### `_close()`

**Prozess**:
1. Schließt WebSocket-Verbindung
2. Wird in asyncio-Loop ausgeführt

---

## 🎯 Besonderheiten

### Threading
- **Separater Thread**: Für asyncio-Loop
- **Daemon-Thread**: Wird automatisch beendet
- **Thread-sicher**: Callback wird im Haupt-Thread aufgerufen

### Fehlerbehandlung
- **Verbindungsfehler**: Werden geloggt, `is_connected = False`
- **JSON-Fehler**: Werden ignoriert
- **Andere Fehler**: Werden geloggt, Verbindung läuft weiter

### Message Queue (Liveticker)
- **Zusätzlich**: Speichert Nachrichten in Queue
- **`get_pending_messages()`**: Gibt pending Nachrichten zurück
- **Verwendung**: Für Dash-Thread-Kompatibilität

---

## 🔄 Datenfluss

```
1. Backend sendet WebSocket-Broadcast
   ↓
2. WebSocket-Client empfängt Nachricht
   ↓
3. JSON wird geparst
   ↓
4. Callback-Funktion wird aufgerufen
   ↓
5. Dashboard aktualisiert UI
```

---

## ✅ Zusammenfassung

Der WebSocket Client bietet:
- ✅ Echtzeit-Updates vom Backend
- ✅ Thread-sichere Implementierung
- ✅ Automatische Verbindungserhaltung (Ping)
- ✅ Fehlerbehandlung
- ✅ Einfache Integration

**Wichtig**: Läuft in separatem Thread, da Dash synchron ist und WebSocket asynchron.

