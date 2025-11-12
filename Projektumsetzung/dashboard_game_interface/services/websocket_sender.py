"""
WebSocket-Sender für Live-Updates an Liveticker-Dashboard

WICHTIG: Das Backend sendet bereits automatisch WebSocket-Nachrichten, wenn Events erstellt werden.
Dieser Sender ist nur für zusätzliche Nachrichten (Timer-Updates, Spiel-Status) gedacht.
"""
import websockets
import asyncio
import json
import threading
from typing import Optional
from config import settings as config_settings


class WebSocketSender:
    """WebSocket-Sender für das Senden von Nachrichten an Liveticker-Dashboard"""
    
    def __init__(self):
        self.ws_url_base = config_settings.WS_URL
        self._connections = {}  # game_id -> websocket connection
        print(f"DEBUG: WebSocketSender initialisiert mit WS_URL: {self.ws_url_base}")
        
    def send_message(self, game_id: int, message: dict):
        """Sendet Nachricht über WebSocket (nicht-blockierend)"""
        if not game_id:
            print(f"DEBUG: WebSocketSender: Keine game_id, überspringe Nachricht")
            return
        try:
            # Führe in separatem Thread aus, um Dash nicht zu blockieren
            thread = threading.Thread(
                target=self._send_message_async,
                args=(game_id, message),
                daemon=True
            )
            thread.start()
        except Exception as e:
            print(f"DEBUG ERROR: Fehler beim Starten des WebSocket-Threads: {e}")
            import traceback
            traceback.print_exc()
    
    def _send_message_async(self, game_id: int, message: dict):
        """Sendet Nachricht asynchron"""
        try:
            # Erstelle neue Event Loop für diesen Thread
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self._send_async(game_id, message))
            loop.close()
        except Exception as e:
            print(f"DEBUG ERROR: Fehler beim asynchronen Senden der WebSocket-Nachricht: {e}")
            import traceback
            traceback.print_exc()
    
    async def _send_async(self, game_id: int, message: dict):
        """Sendet Nachricht über WebSocket"""
        ws_url = f"{self.ws_url_base}/ws/games/{game_id}"
        print(f"DEBUG: WebSocketSender: Versuche Verbindung zu {ws_url}")
        print(f"DEBUG: WebSocketSender: Nachricht: {json.dumps(message, indent=2)}")
        try:
            # Öffne temporäre Verbindung zum Senden
            async with websockets.connect(ws_url, ping_interval=None) as websocket:
                await websocket.send(json.dumps(message))
                print(f"DEBUG: WebSocketSender: Nachricht gesendet für Spiel {game_id}")
                # Warte kurz auf Bestätigung
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=1.0)
                    print(f"DEBUG: WebSocketSender: Antwort erhalten: {response}")
                except asyncio.TimeoutError:
                    print(f"DEBUG: WebSocketSender: Keine Antwort erhalten (Timeout)")
                    pass  # Keine Antwort notwendig
        except websockets.exceptions.InvalidURI:
            print(f"DEBUG ERROR: WebSocketSender: Ungültige URI: {ws_url}")
        except websockets.exceptions.ConnectionClosed:
            print(f"DEBUG ERROR: WebSocketSender: Verbindung geschlossen für Spiel {game_id}")
        except Exception as e:
            print(f"DEBUG ERROR: WebSocketSender: Fehler für Spiel {game_id}: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
    
    def send_game_started(self, game_id: int):
        """Sendet Spiel-Start-Nachricht"""
        message = {
            "type": "game_started",
            "game_id": game_id,
            "timestamp": None
        }
        print(f"DEBUG: WebSocketSender: send_game_started für Spiel {game_id}")
        self.send_message(game_id, message)
    
    def send_event_created(self, game_id: int, event_data: dict):
        """Sendet Event-Erstellt-Nachricht
        
        HINWEIS: Das Backend sendet bereits automatisch WebSocket-Nachrichten bei Event-Erstellung.
        Diese Methode ist nur für manuelle Nachrichten gedacht.
        """
        message = {
            "type": "event_created",
            "game_id": game_id,
            "event": event_data
        }
        print(f"DEBUG: WebSocketSender: send_event_created für Spiel {game_id}")
        self.send_message(game_id, message)
    
    def send_timer_update(self, game_id: int, seconds: int, phase: str, is_running: bool):
        """Sendet Timer-Update-Nachricht"""
        message = {
            "type": "timer_update",
            "game_id": game_id,
            "seconds": seconds,
            "phase": phase,
            "is_running": is_running
        }
        print(f"DEBUG: WebSocketSender: send_timer_update für Spiel {game_id}: {seconds}s, Phase: {phase}, Running: {is_running}")
        self.send_message(game_id, message)
    
    def send_game_status_change(self, game_id: int, status: str):
        """Sendet Spiel-Status-Änderung"""
        message = {
            "type": "game_status_change",
            "game_id": game_id,
            "status": status
        }
        print(f"DEBUG: WebSocketSender: send_game_status_change für Spiel {game_id}: {status}")
        self.send_message(game_id, message)


# Globale Instanz
websocket_sender = WebSocketSender()
