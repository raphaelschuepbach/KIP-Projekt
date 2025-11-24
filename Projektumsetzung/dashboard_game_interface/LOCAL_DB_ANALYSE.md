# Local DB Analyse: Offline-Modus Datenbank

Diese Dokumentation beschreibt die lokale SQLite-Datenbank für den Offline-Modus.

---

## 📋 Übersicht

Die **Local DB** ermöglicht es, Events auch dann zu erfassen, wenn das Backend nicht erreichbar ist.

**Datei**: `local_game_interface.db`  
**Typ**: SQLite  
**Verwendung**: Nur im Spiel-Interface-Dashboard

---

## 🏗️ Datenbank-Schema

### Tabellen

#### 1. Players
```sql
CREATE TABLE players (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    role TEXT NOT NULL,
    created_at TEXT,
    synced_to_server INTEGER DEFAULT 0
)
```

**Zweck**: Lokale Kopie der Spieler-Daten

#### 2. Games
```sql
CREATE TABLE games (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    server_id INTEGER,
    opponent_name TEXT NOT NULL,
    game_date TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT,
    finished_at TEXT,
    synced_to_server INTEGER DEFAULT 0
)
```

**Zweck**: Lokale Spiele (mit `server_id` für Synchronisation)

#### 3. GamePlayers
```sql
CREATE TABLE game_players (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_id INTEGER,
    player_id INTEGER,
    line_number INTEGER,
    is_active INTEGER,
    FOREIGN KEY (game_id) REFERENCES games(id)
)
```

**Zweck**: Spieler-Zuordnungen zu Spielen

#### 4. Events
```sql
CREATE TABLE events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    server_id INTEGER,
    game_id INTEGER,
    event_type TEXT NOT NULL,
    player_id INTEGER,
    line_number INTEGER,
    game_time INTEGER,
    timestamp TEXT,
    is_deleted INTEGER DEFAULT 0,
    synced_to_server INTEGER DEFAULT 0,
    FOREIGN KEY (game_id) REFERENCES games(id)
)
```

**Zweck**: Lokale Events (mit `server_id` für Synchronisation)

---

## 🔧 Funktionsweise

### Initialisierung

```python
class LocalDB:
    def __init__(self, db_path: str = None):
        self.db_path = db_path or config_settings.LOCAL_DB_PATH
        self._init_database()
```

- Erstellt Datenbank-Datei, falls nicht vorhanden
- Erstellt alle Tabellen, falls nicht vorhanden

### Event-Speicherung

#### `insert_event(event_data)`
1. Fügt Event in lokale DB ein
2. Setzt `synced_to_server = 0` (nicht synchronisiert)
3. Gibt lokale ID zurück

#### `get_pending_events()`
- Lädt alle Events mit `synced_to_server = 0`
- Wird vom Sync Manager verwendet

#### `mark_event_synced(local_id, server_id)`
- Setzt `synced_to_server = 1`
- Speichert `server_id` (für spätere Updates)

### Synchronisation

#### Push (Lokal → Server)
1. Sync Manager lädt `pending_events`
2. Sendet Events via API
3. Markiert Events als synchronisiert

#### Pull (Server → Lokal)
1. Sync Manager lädt Events vom Server
2. Speichert Events lokal (wird nicht überschrieben, wenn lokal vorhanden)

---

## 🔄 Synchronisations-Flow

```
1. Event wird lokal erstellt
   ↓
2. Event hat synced_to_server = 0
   ↓
3. Sync Manager prüft Backend-Verbindung
   ↓
4. Wenn Online: Event wird gesendet
   ↓
5. Server gibt server_id zurück
   ↓
6. Event wird als synchronisiert markiert (synced_to_server = 1)
```

---

## ⚠️ Konflikte

### Problem
Was passiert, wenn ein Event lokal erstellt wird, aber das Backend bereits ein Event mit gleichem `game_time` hat?

### Lösung
- Events werden **nicht überschrieben**, wenn lokal vorhanden
- `server_id` wird gespeichert, um Duplikate zu vermeiden
- Bei Konflikten: Lokales Event hat Priorität

---

## ✅ Zusammenfassung

Die Local DB bietet:
- ✅ Offline-Event-Erfassung
- ✅ Automatische Synchronisation
- ✅ Konflikt-Vermeidung
- ✅ Transparente Nutzung (Benutzer merkt keinen Unterschied)

