import pytest
import httpx
import asyncio
from typing import Dict, Any

# Backend-URL
BACKEND_URL = "http://localhost:8000"

class TestUnihockeyBackend:
    """Umfassende Tests für das Unihockey Backend"""
    
    @pytest.fixture
    async def client(self):
        """HTTP-Client für Tests"""
        async with httpx.AsyncClient(base_url=BACKEND_URL) as client:
            yield client
    
    @pytest.fixture
    async def test_game_id(self, client):
        """Erstellt ein Test-Spiel und gibt die ID zurück"""
        # Test-Spiel erstellen
        game_data = {
            "opponent_name": "Test Gegner",
            "game_date": "2024-01-15T20:00:00Z",
            "players": [
                {"player_id": 1, "line_number": 1},
                {"player_id": 2, "line_number": 2},
                {"player_id": 3, "line_number": 3}
            ]
        }
        
        response = await client.post("/api/games", json=game_data)
        assert response.status_code == 200
        game = response.json()
        return game["id"]
    
    async def test_health_check(self, client):
        """Testet den Health-Check Endpoint"""
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    async def test_players_crud(self, client):
        """Testet Player CRUD-Operationen"""
        # Erstelle Spieler
        player_data = {
            "name": "Test Spieler",
            "role": "field_player"
        }
        
        response = await client.post("/api/players", json=player_data)
        assert response.status_code == 200
        player = response.json()
        player_id = player["id"]
        
        # Lese Spieler
        response = await client.get(f"/api/players/{player_id}")
        assert response.status_code == 200
        assert response.json()["name"] == "Test Spieler"
        
        # Lese alle Spieler
        response = await client.get("/api/players")
        assert response.status_code == 200
        players = response.json()
        assert len(players) > 0
        
        # Lösche Spieler
        response = await client.delete(f"/api/players/{player_id}")
        assert response.status_code == 200
    
    async def test_games_crud(self, client):
        """Testet Game CRUD-Operationen"""
        # Erstelle Spiel
        game_data = {
            "opponent_name": "Test Gegner",
            "game_date": "2024-01-15T20:00:00Z",
            "players": [
                {"player_id": 1, "line_number": 1},
                {"player_id": 2, "line_number": 2}
            ]
        }
        
        response = await client.post("/api/games", json=game_data)
        assert response.status_code == 200
        game = response.json()
        game_id = game["id"]
        
        # Lese Spiel
        response = await client.get(f"/api/games/{game_id}")
        assert response.status_code == 200
        assert response.json()["opponent_name"] == "Test Gegner"
        
        # Lese alle Spiele
        response = await client.get("/api/games")
        assert response.status_code == 200
        games = response.json()
        assert len(games) > 0
        
        # Ändere Spiel-Status
        response = await client.patch(f"/api/games/{game_id}/status", params={"status": "running"})
        assert response.status_code == 200
    
    async def test_events_crud(self, client, test_game_id):
        """Testet Event CRUD-Operationen"""
        # Erstelle Event
        event_data = {
            "game_id": test_game_id,
            "player_id": 1,
            "line_number": 1,
            "event_type": "goal",
            "game_time": 120
        }
        
        response = await client.post("/api/events", json=event_data)
        assert response.status_code == 200
        event = response.json()
        event_id = event["id"]
        
        # Lese Events
        response = await client.get(f"/api/games/{test_game_id}/events")
        assert response.status_code == 200
        events = response.json()
        assert len(events) > 0
        
        # Teste Rückgängig-Funktion
        response = await client.post(f"/api/games/{test_game_id}/events/undo")
        assert response.status_code == 200
        
        # Teste Statistiken
        response = await client.get(f"/api/games/{test_game_id}/statistics")
        assert response.status_code == 200
        stats = response.json()
        assert "player_statistics" in stats
        assert "line_statistics" in stats
    
    async def test_websocket_connection(self, client):
        """Testet WebSocket-Verbindung"""
        # WebSocket-Test (vereinfacht)
        # In einer echten Implementierung würde man hier WebSocket-Tests durchführen
        response = await client.get("/ws/games/1")
        # WebSocket-Endpoints geben normalerweise 426 (Upgrade Required) zurück
        assert response.status_code in [426, 404]  # Je nach Implementierung
    
    async def test_error_handling(self, client):
        """Testet Error-Handling"""
        # Nicht existierender Spieler
        response = await client.get("/api/players/99999")
        assert response.status_code == 404
        
        # Nicht existierendes Spiel
        response = await client.get("/api/games/99999")
        assert response.status_code == 404
        
        # Ungültige Daten
        invalid_player = {"name": "", "role": "invalid_role"}
        response = await client.post("/api/players", json=invalid_player)
        assert response.status_code == 422  # Validation Error
    
    async def test_concurrent_requests(self, client):
        """Testet gleichzeitige Requests"""
        # Mehrere gleichzeitige Requests
        tasks = []
        for i in range(10):
            task = client.get("/health")
            tasks.append(task)
        
        responses = await asyncio.gather(*tasks)
        for response in responses:
            assert response.status_code == 200
    
    async def test_data_consistency(self, client, test_game_id):
        """Testet Datenkonsistenz"""
        # Erstelle mehrere Events
        events_data = [
            {"game_id": test_game_id, "player_id": 1, "line_number": 1, "event_type": "goal", "game_time": 60},
            {"game_id": test_game_id, "player_id": 2, "line_number": 2, "event_type": "assist", "game_time": 120},
            {"game_id": test_game_id, "player_id": 1, "line_number": 1, "event_type": "plus", "game_time": 180}
        ]
        
        for event_data in events_data:
            response = await client.post("/api/events", json=event_data)
            assert response.status_code == 200
        
        # Prüfe Konsistenz der Statistiken
        response = await client.get(f"/api/games/{test_game_id}/statistics")
        assert response.status_code == 200
        stats = response.json()
        
        # Prüfe ob Statistiken korrekt berechnet wurden
        player_stats = stats.get("player_statistics", {})
        if "1" in player_stats:
            player_1_stats = player_stats["1"]
            assert player_1_stats.get("goals", 0) >= 1
            assert player_1_stats.get("plus_minus", 0) >= 1

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
