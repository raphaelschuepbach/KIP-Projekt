import requests
import json
from typing import List, Dict, Any, Optional
from config import BACKEND_URL

class UnihockeyAPIClient:
    def __init__(self, base_url: str = BACKEND_URL):
        self.base_url = base_url
        self.session = requests.Session()
    
    def get_health(self) -> Dict[str, Any]:
        """Health Check"""
        response = self.session.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
    
    def get_players(self) -> List[Dict[str, Any]]:
        """Alle Spieler abrufen"""
        response = self.session.get(f"{self.base_url}/api/players")
        response.raise_for_status()
        return response.json()
    
    def get_games(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Alle Spiele abrufen"""
        params = {"status": status} if status else {}
        response = self.session.get(f"{self.base_url}/api/games", params=params)
        response.raise_for_status()
        return response.json()
    
    def get_game(self, game_id: int) -> Dict[str, Any]:
        """Einzelnes Spiel abrufen"""
        response = self.session.get(f"{self.base_url}/api/games/{game_id}")
        response.raise_for_status()
        return response.json()
    
    def get_game_events(self, game_id: int) -> List[Dict[str, Any]]:
        """Events eines Spiels abrufen"""
        response = self.session.get(f"{self.base_url}/api/games/{game_id}/events")
        response.raise_for_status()
        return response.json()
    
    def get_game_statistics(self, game_id: int) -> Dict[str, Any]:
        """Statistiken eines Spiels abrufen"""
        response = self.session.get(f"{self.base_url}/api/games/{game_id}/statistics")
        response.raise_for_status()
        return response.json()
    
    def create_event(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Neues Event erstellen"""
        response = self.session.post(f"{self.base_url}/api/events", json=event_data)
        response.raise_for_status()
        return response.json()
    
    def undo_latest_event(self, game_id: int) -> Dict[str, Any]:
        """Letztes Event rückgängig machen"""
        response = self.session.post(f"{self.base_url}/api/games/{game_id}/events/undo")
        response.raise_for_status()
        return response.json()
