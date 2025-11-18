"""
REST-API-Client für Backend-Kommunikation (Liveticker-Dashboard)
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
    
    # Games
    def get_games(self, status: Optional[str] = None) -> List[Dict]:
        """Lädt alle Spiele, optional gefiltert nach Status"""
        params = {"status": status} if status else {}
        return self._request("GET", "/api/games", params=params)
    
    def get_game(self, game_id: int) -> Dict:
        """Lädt ein Spiel mit Details"""
        return self._request("GET", f"/api/games/{game_id}")
    
    def get_player(self, player_id: int) -> Dict:
        """Lädt einen Spieler"""
        return self._request("GET", f"/api/players/{player_id}")
    
    # Events
    def get_game_events(self, game_id: int) -> List[Dict]:
        """Lädt alle Events eines Spiels"""
        return self._request("GET", f"/api/events/games/{game_id}")
    
    # Statistics
    def get_statistics(self, game_id: int) -> Dict:
        """Lädt Statistiken für ein Spiel"""
        return self._request("GET", f"/api/events/games/{game_id}/statistics")
    
    # Narrative Summary
    def save_narrative_summary(self, game_id: int, narrative_summary: str) -> Dict:
        """Speichert die narrative Zusammenfassung für ein Spiel"""
        return self._request("PUT", f"/api/games/{game_id}/narrative-summary", json={"narrative_summary": narrative_summary})


# Globale Instanz
api_client = ApiClient()

