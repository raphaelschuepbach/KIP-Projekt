# Sync Manager Analyse: Offline-Synchronisation

Diese Dokumentation beschreibt den Sync Manager für die Synchronisation lokaler Events mit dem Backend.

---

## 📋 Übersicht

Der **Sync Manager** synchronisiert lokale Events (aus der Local DB) mit dem Backend, wenn die Verbindung wiederhergestellt wird.

**Verwendung**: Nur im Spiel-Interface-Dashboard  
**Threading**: Läuft in separatem Thread (daemon)

---

## 🔧 Funktionsweise

### Initialisierung

```python
class SyncManager:
    def __init__(self, local_db: LocalDB = None, api_client: ApiClient = None):
        self.local_db = local_db or LocalDB()
        self.api_client = api_client or ApiClient()
        self.sync_interval = config_settings.SYNC_INTERVAL
        self.is_running = False
```

### Start/Stop

#### `start()`
- Startet periodische Synchronisation
- Läuft in separatem Thread (daemon)
- Thread wird automatisch beendet, wenn Haupt-Thread endet

#### `stop()`
- Stoppt Synchronisation
- Wartet auf Thread-Ende (timeout: 2 Sekunden)

### Haupt-Loop

```python
def _sync_loop(self):
    while self.is_running:
        try:
            self.sync_all()
        except Exception as e:
            print(f"Sync-Fehler: {e}")
        time.sleep(self.sync_interval)
```

- Läuft kontinuierlich
- Ruft `sync_all()` periodisch auf
- Fehler werden abgefangen (Sync läuft weiter)

---

## 🔄 Synchronisations-Prozess

### `sync_all()`

#### 1. Verbindungsprüfung
```python
try:
    self.api_client.health_check()
    is_online = True
except:
    is_online = False
```

- Prüft, ob Backend erreichbar ist
- Wenn Offline: Keine Synchronisation

#### 2. Push: Lokale Events → Server
```python
self.sync_pending_events()
```

- Lädt alle Events mit `synced_to_server = 0`
- Sendet jedes Event via API
- Markiert als synchronisiert bei Erfolg

#### 3. Pull: Server → Lokale DB
```python
self.sync_game_events()
```

- Lädt Events vom Server
- Speichert lokal (wird nicht überschrieben)

---

## 📤 Push-Synchronisation

### `sync_pending_events()`

**Prozess**:
1. Lädt `pending_events` aus Local DB
2. Für jedes Event:
   - Konvertiert lokales Format zu API-Format
   - Sendet via `api_client.create_event()`
   - Bei Erfolg: `mark_event_synced(local_id, server_id)`
   - Bei Fehler: Event bleibt pending

**Fehlerbehandlung**:
- Fehler werden geloggt
- Event bleibt pending für nächsten Sync
- Sync läuft weiter

---

## 📥 Pull-Synchronisation

### `sync_game_events(game_id)`

**Prozess**:
1. Lädt Events vom Server via API
2. Für jedes Event:
   - Prüft, ob lokal bereits vorhanden
   - Wenn nicht: Speichert lokal
   - Wenn vorhanden: Überschreibt nicht

**Konflikt-Vermeidung**:
- Lokale Events haben Priorität
- Server-Events werden nicht überschrieben, wenn lokal vorhanden

---

## 🎯 Offline-Event-Erstellung

### `create_event_offline(event_data)`

**Prozess**:
1. Fügt Timestamp hinzu
2. Speichert in Local DB (`insert_event()`)
3. Versucht sofort zu synchronisieren
4. Bei Fehler: Event bleibt pending

**Verwendung**: Wird aufgerufen, wenn Backend nicht erreichbar ist

---

## 🔄 Undo im Offline-Modus

### `undo_event_offline(game_id)`

**Prozess**:
1. Lädt letztes Event aus Local DB
2. Markiert als gelöscht (`mark_event_deleted()`)
3. Wenn Event bereits auf Server:
   - Sendet Undo-Request
4. Wenn Event nur lokal:
   - Bleibt als gelöscht markiert

---

## ⚙️ Konfiguration

### Sync-Interval
- **Standard**: Konfigurierbar in `config.py`
- **Typisch**: 5-10 Sekunden
- **Anpassbar**: Via `.env` Datei

### Threading
- **Thread-Typ**: Daemon-Thread
- **Vorteil**: Wird automatisch beendet, wenn Haupt-Thread endet
- **Nachteil**: Kann nicht explizit gestoppt werden (außer via `stop()`)

---

## 🔍 Fehlerbehandlung

### Verbindungsfehler
- Werden abgefangen
- Sync läuft weiter
- Nächster Versuch nach `sync_interval`

### API-Fehler
- Werden geloggt
- Event bleibt pending
- Wird beim nächsten Sync erneut versucht

### Datenbank-Fehler
- Werden geloggt
- Sync läuft weiter
- Events bleiben in Local DB

---

## ✅ Zusammenfassung

Der Sync Manager bietet:
- ✅ Automatische Synchronisation
- ✅ Periodische Updates
- ✅ Fehlerbehandlung
- ✅ Transparente Nutzung
- ✅ Thread-sicher

**Wichtig**: Läuft kontinuierlich im Hintergrund und synchronisiert automatisch, wenn Backend erreichbar ist.

