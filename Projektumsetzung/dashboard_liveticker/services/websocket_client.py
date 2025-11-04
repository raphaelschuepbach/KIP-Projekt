"""
WebSocket-Client für Live-Updates (Liveticker-Dashboard)
"""
import websockets
import asyncio
import json
import threading
from typing import Callable, Optional
from config import settings as config_settings


class WebSocketClient:
    def __init__(self, game_id: int, callback: Callable = None):
        self.game_id = game_id
        self.callback = callback
        self.ws_url = f"{config_settings.WS_URL}/ws/games/{game_id}"
        self.websocket = None
        self.is_connected = False
        self.thread = None
        self.loop = None
        self.message_queue = []
    
    def connect(self):
        """Startet WebSocket-Verbindung in separatem Thread"""
        if self.is_connected:
            return
        
        self.thread = threading.Thread(target=self._run_async, daemon=True)
        self.thread.start()
    
    def disconnect(self):
        """Trennt WebSocket-Verbindung"""
        self.is_connected = False
        if self.loop:
            asyncio.run_coroutine_threadsafe(self._close(), self.loop)
    
    def _run_async(self):
        """Führt asyncio-Loop in Thread aus"""
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self._connect())
    
    async def _connect(self):
        """Stellt WebSocket-Verbindung her"""
        try:
            async with websockets.connect(self.ws_url) as websocket:
                self.websocket = websocket
                self.is_connected = True
                
                # Sende Ping alle 30 Sekunden
                ping_task = asyncio.create_task(self._ping_loop())
                
                # Höre auf Nachrichten
                async for message in websocket:
                    try:
                        data = json.loads(message)
                        if self.callback:
                            # Queue für Dash-Thread
                            self.message_queue.append(data)
                            self.callback(data)
                    except json.JSONDecodeError:
                        pass
                    except Exception as e:
                        print(f"WebSocket-Fehler: {e}")
                
                ping_task.cancel()
        except Exception as e:
            print(f"WebSocket-Verbindungsfehler: {e}")
            self.is_connected = False
    
    async def _ping_loop(self):
        """Sendet regelmäßige Ping-Nachrichten"""
        while self.is_connected:
            try:
                await asyncio.sleep(30)
                if self.websocket:
                    await self.websocket.send(json.dumps({"type": "ping"}))
            except:
                break
    
    async def _close(self):
        """Schließt WebSocket-Verbindung"""
        if self.websocket:
            await self.websocket.close()
    
    def get_pending_messages(self) -> list:
        """Gibt pending Nachrichten zurück und leert Queue"""
        messages = self.message_queue.copy()
        self.message_queue.clear()
        return messages

