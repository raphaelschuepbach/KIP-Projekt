from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from ..websocket.manager import ConnectionManager

router = APIRouter()
manager = ConnectionManager()

@router.websocket("/ws/games/{game_id}")
async def websocket_endpoint(websocket: WebSocket, game_id: int):
    await manager.connect(websocket, game_id)
    try:
        while True:
            # Warte auf Nachrichten (Ping/Pong zur Verbindungserhaltung)
            data = await websocket.receive_text()
            # Optional: Echo zurücksenden
            await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(websocket, game_id)
