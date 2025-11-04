"""
REST-API-Client für Backend-Kommunikation
"""
import requests
from typing import Dict, List, Optional, Any
from config import settings


class ApiClient:
    def __init__(self, base_url: str = None):
        self.base_url = base_url or settings.BACKEND_URL
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json"
        })
    
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Führt HTTP-Request aus"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json() if response.content else {}
        except requests.exceptions.RequestException as e:
            raise Exception(f"API-Request fehlgeschlagen: {e}")
    
    # Players
    def get_players(self) -> List[Dict]:
        """Lädt alle Spieler"""
        return self._request("GET", "/api/players")
    
    def get_player(self, player_id: int) -> Dict:
        """Lädt einen Spieler"""
        return self._request("GET", f"/api/players/{player_id}")
    
    def create_player(self, player_data: Dict) -> Dict:
        """Erstellt einen Spieler"""
        return self._request("POST", "/api/players", json=player_data)
    
    # Games
    def get_games(self, status: Optional[str] = None) -> List[Dict]:
        """Lädt alle Spiele, optional gefiltert nach Status"""
        params = {"status": status} if status else {}
        return self._request("GET", "/api/games", params=params)
    
    def get_game(self, game_id: int) -> Dict:
        """Lädt ein Spiel mit Details"""
        return self._request("GET", f"/api/games/{game_id}")
    
    def create_game(self, game_data: Dict) -> Dict:
        """Erstellt ein Spiel"""
        return self._request("POST", "/api/games", json=game_data)
    
    def update_game_status(self, game_id: int, status: str) -> Dict:
        """Aktualisiert Spiel-Status"""
        return self._request("PATCH", f"/api/games/{game_id}/status", params={"status": status})
    
    def get_game_players(self, game_id: int) -> List[Dict]:
        """Lädt Spieler eines Spiels"""
        return self._request("GET", f"/api/games/{game_id}/players")
    
    # Events
    def create_event(self, event_data: Dict) -> Dict:
        """Erstellt ein Event"""
        return self._request("POST", "/api/events", json=event_data)
    
    def get_game_events(self, game_id: int) -> List[Dict]:
        """Lädt alle Events eines Spiels"""
        return self._request("GET", f"/api/games/{game_id}/events")
    
    def undo_latest_event(self, game_id: int) -> Dict:
        """Macht letztes Event rückgängig"""
        return self._request("POST", f"/api/games/{game_id}/events/undo")
    
    def get_statistics(self, game_id: int) -> Dict:
        """Lädt Statistiken für ein Spiel"""
        return self._request("GET", f"/api/games/{game_id}/statistics")
    
    def health_check(self) -> Dict:
        """Health-Check"""
        return self._request("GET", "/health")


# Globale Instanz
api_client = ApiClient()

