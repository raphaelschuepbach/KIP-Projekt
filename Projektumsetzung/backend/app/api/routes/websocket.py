from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.websocket.manager import manager

router = APIRouter()


@router.websocket("/ws/games/{game_id}")
async def websocket_endpoint(websocket: WebSocket, game_id: int):
    """WebSocket-Endpoint für Live-Updates eines Spiels"""
    await manager.connect(websocket, game_id)
    try:
        while True:
            # Warte auf Nachrichten (Ping/Pong zur Verbindungserhaltung)
            data = await websocket.receive_text()
            # Echo zurücksenden
            await websocket.send_json({"type": "pong", "message": "Connection active"})
    except WebSocketDisconnect:
        manager.disconnect(websocket, game_id)

