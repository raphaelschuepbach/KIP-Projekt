from fastapi import WebSocket
from typing import List, Dict
import json


class ConnectionManager:
    def __init__(self):
        # Dictionary: game_id -> List[WebSocket]
        self.active_connections: Dict[int, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, game_id: int):
        """Akzeptiert WebSocket-Verbindung und fügt sie zu game_id hinzu"""
        await websocket.accept()
        if game_id not in self.active_connections:
            self.active_connections[game_id] = []
        self.active_connections[game_id].append(websocket)
    
    def disconnect(self, websocket: WebSocket, game_id: int):
        """Entfernt WebSocket-Verbindung"""
        if game_id in self.active_connections:
            try:
                self.active_connections[game_id].remove(websocket)
            except ValueError:
                pass
    
    async def broadcast_to_game(self, game_id: int, message: dict):
        """Sendet Nachricht an alle Verbindungen eines Spiels"""
        if game_id in self.active_connections:
            disconnected = []
            for connection in self.active_connections[game_id]:
                try:
                    await connection.send_json(message)
                except:
                    disconnected.append(connection)
            
            # Entferne getrennte Verbindungen
            for conn in disconnected:
                self.disconnect(conn, game_id)


manager = ConnectionManager()

