"""
SQLite-Lokaldatenbank für Offline-Modus
"""
import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional, Any
from pathlib import Path
from config import settings as config_settings


class LocalDB:
    def __init__(self, db_path: str = None):
        self.db_path = db_path or config_settings.LOCAL_DB_PATH
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
    
    def _init_database(self):
        """Initialisiert Datenbank-Schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Players-Tabelle
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                created_at TEXT,
                synced_to_server INTEGER DEFAULT 0
            )
        """)
        
        # Games-Tabelle
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS games (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                server_id INTEGER,
                opponent_name TEXT NOT NULL,
                game_date TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT,
                finished_at TEXT,
                synced_to_server INTEGER DEFAULT 0
            )
        """)
        
        # GamePlayers-Tabelle
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS game_players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                game_id INTEGER NOT NULL,
                player_id INTEGER NOT NULL,
                line_number INTEGER,
                is_active INTEGER DEFAULT 1,
                FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE
            )
        """)
        
        # Events-Tabelle
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                server_id INTEGER,
                game_id INTEGER NOT NULL,
                player_id INTEGER,
                line_number INTEGER,
                event_type TEXT NOT NULL,
                game_time INTEGER NOT NULL,
                timestamp TEXT,
                is_deleted INTEGER DEFAULT 0,
                synced_to_server INTEGER DEFAULT 0,
                FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE
            )
        """)
        
        conn.commit()
        conn.close()
    
    def get_connection(self):
        """Gibt Datenbank-Verbindung zurück"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    # Players
    def insert_player(self, player: Dict):
        """Fügt Spieler ein"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO players (id, name, role, created_at, synced_to_server)
            VALUES (?, ?, ?, ?, ?)
        """, (
            player["id"],
            player["name"],
            player["role"],
            datetime.utcnow().isoformat(),
            1  # Annahme: Von Server synchronisiert
        ))
        conn.commit()
        conn.close()
    
    def get_players(self) -> List[Dict]:
        """Gibt alle Spieler zurück"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM players ORDER BY name")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    # Games
    def insert_game(self, game: Dict) -> int:
        """Fügt Spiel ein und gibt lokale ID zurück"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO games (server_id, opponent_name, game_date, status, created_at, synced_to_server)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            game.get("id"),
            game["opponent_name"],
            game["game_date"],
            game.get("status", "setup"),
            datetime.utcnow().isoformat(),
            0  # Noch nicht synchronisiert
        ))
        game_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return game_id
    
    def get_game(self, local_id: int) -> Optional[Dict]:
        """Gibt Spiel zurück"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM games WHERE id = ?", (local_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def get_pending_games(self) -> List[Dict]:
        """Gibt nicht synchronisierte Spiele zurück"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM games WHERE synced_to_server = 0")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def mark_game_synced(self, local_id: int, server_id: int):
        """Markiert Spiel als synchronisiert"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE games SET synced_to_server = 1, server_id = ? WHERE id = ?
        """, (server_id, local_id))
        conn.commit()
        conn.close()
    
    # GamePlayers
    def insert_game_players(self, game_id: int, players: List[Dict]):
        """Fügt Spieler-Spiel-Zuordnungen ein"""
        conn = self.get_connection()
        cursor = conn.cursor()
        for player in players:
            cursor.execute("""
                INSERT INTO game_players (game_id, player_id, line_number, is_active)
                VALUES (?, ?, ?, ?)
            """, (
                game_id,
                player["player_id"],
                player.get("line_number"),
                1
            ))
        conn.commit()
        conn.close()
    
    def get_game_players(self, game_id: int) -> List[Dict]:
        """Gibt Spieler eines Spiels zurück"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM game_players WHERE game_id = ?", (game_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    # Events
    def insert_event(self, event: Dict) -> int:
        """Fügt Event ein und gibt lokale ID zurück"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO events (server_id, game_id, player_id, line_number, event_type, game_time, timestamp, is_deleted, synced_to_server)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            event.get("id"),  # Server-ID falls vorhanden
            event["game_id"],
            event.get("player_id"),
            event.get("line_number"),
            event["event_type"],
            event["game_time"],
            event.get("timestamp", datetime.utcnow().isoformat()),
            event.get("is_deleted", 0),
            0  # Noch nicht synchronisiert
        ))
        event_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return event_id
    
    def get_events(self, game_id: int) -> List[Dict]:
        """Gibt Events eines Spiels zurück"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM events 
            WHERE game_id = ? AND is_deleted = 0
            ORDER BY game_time ASC, timestamp ASC
        """, (game_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def get_pending_events(self) -> List[Dict]:
        """Gibt nicht synchronisierte Events zurück"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM events 
            WHERE synced_to_server = 0 AND is_deleted = 0
        """)
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def mark_event_synced(self, local_id: int, server_id: int):
        """Markiert Event als synchronisiert"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE events SET synced_to_server = 1, server_id = ? WHERE id = ?
        """, (server_id, local_id))
        conn.commit()
        conn.close()
    
    def get_latest_event(self, game_id: int) -> Optional[Dict]:
        """Gibt neuestes Event eines Spiels zurück"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM events 
            WHERE game_id = ? AND is_deleted = 0
            ORDER BY timestamp DESC LIMIT 1
        """, (game_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def mark_event_deleted(self, event_id: int):
        """Markiert Event als gelöscht"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE events SET is_deleted = 1 WHERE id = ?
        """, (event_id,))
        conn.commit()
        conn.close()

