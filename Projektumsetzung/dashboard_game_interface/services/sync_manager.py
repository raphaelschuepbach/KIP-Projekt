"""
Sync-Manager für Offline-Modus
"""
import asyncio
import threading
import time
from typing import Dict, List, Optional
from services.local_db import LocalDB
from services.api_client import ApiClient
from config import settings as config_settings


class SyncManager:
    def __init__(self, local_db: LocalDB = None, api_client: ApiClient = None):
        self.local_db = local_db or LocalDB()
        self.api_client = api_client or ApiClient()
        self.sync_interval = config_settings.SYNC_INTERVAL
        self.is_running = False
        self.sync_thread = None
    
    def start(self):
        """Startet periodische Synchronisation"""
        if self.is_running:
            return
        
        self.is_running = True
        self.sync_thread = threading.Thread(target=self._sync_loop, daemon=True)
        self.sync_thread.start()
    
    def stop(self):
        """Stoppt Synchronisation"""
        self.is_running = False
        if self.sync_thread:
            self.sync_thread.join(timeout=2)
    
    def _sync_loop(self):
        """Haupt-Sync-Loop"""
        while self.is_running:
            try:
                self.sync_all()
            except Exception as e:
                print(f"Sync-Fehler: {e}")
            
            time.sleep(self.sync_interval)
    
    def sync_all(self):
        """Synchronisiert alle pending Änderungen"""
        try:
            # Prüfe ob Backend erreichbar ist
            self.api_client.health_check()
            is_online = True
        except:
            is_online = False
        
        if not is_online:
            return  # Offline - keine Sync möglich
        
        # Push: Sende lokale Events → Server
        self.sync_pending_events()
        
        # Pull: Hole neue Events vom Server
        self.sync_game_events()
    
    def sync_pending_events(self):
        """Synchronisiert lokale Events zum Server"""
        pending_events = self.local_db.get_pending_events()
        
        for event in pending_events:
            try:
                # Konvertiere lokales Event-Format zu API-Format
                event_data = {
                    "game_id": event["game_id"],
                    "player_id": event.get("player_id"),
                    "line_number": event.get("line_number"),
                    "event_type": event["event_type"],
                    "game_time": event["game_time"]
                }
                
                # Sende zum Server
                response = self.api_client.create_event(event_data)
                
                # Markiere als synchronisiert
                self.local_db.mark_event_synced(event["id"], response["id"])
                
            except Exception as e:
                print(f"Fehler beim Synchronisieren von Event {event['id']}: {e}")
                # Event bleibt pending für nächsten Sync
    
    def sync_game_events(self, game_id: Optional[int] = None):
        """Synchronisiert Events vom Server"""
        if game_id:
            try:
                events = self.api_client.get_game_events(game_id)
                for event in events:
                    # Speichere Event lokal (wird nicht überschrieben wenn lokal vorhanden)
                    self.local_db.insert_event(event)
            except Exception as e:
                print(f"Fehler beim Synchronisieren von Events für Spiel {game_id}: {e}")
    
    def create_event_offline(self, event_data: Dict) -> int:
        """Erstellt Event offline (lokale Speicherung)"""
        # Füge Timestamp hinzu
        from datetime import datetime
        event_data["timestamp"] = datetime.utcnow().isoformat()
        
        # Speichere lokal
        local_id = self.local_db.insert_event(event_data)
        
        # Versuche sofort zu synchronisieren
        try:
            self.sync_all()
        except:
            pass  # Bleibt pending für nächsten Sync
        
        return local_id
    
    def undo_event_offline(self, game_id: int) -> bool:
        """Macht letztes Event offline rückgängig"""
        event = self.local_db.get_latest_event(game_id)
        if not event:
            return False
        
        # Markiere als gelöscht
        self.local_db.mark_event_deleted(event["id"])
        
        # Versuche sofort zu synchronisieren
        try:
            if event.get("server_id"):
                # Event ist bereits auf Server - sende Undo
                self.api_client.undo_latest_event(event["server_id"])
        except:
            pass  # Bleibt pending für nächsten Sync
        
        return True

