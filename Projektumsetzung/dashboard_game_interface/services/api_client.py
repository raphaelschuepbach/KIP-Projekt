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
        print(f"DEBUG: ApiClient initialisiert mit BASE_URL: {self.base_url}")
    
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Führt HTTP-Request aus"""
        url = f"{self.base_url}{endpoint}"
        print(f"DEBUG: API Request: {method} {url}")
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            result = response.json() if response.content else {}
            print(f"DEBUG: API Response erfolgreich: {result}")
            return result
        except requests.exceptions.RequestException as e:
            error_msg = f"API-Request fehlgeschlagen: {e}"
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_detail = e.response.json()
                    error_msg += f" - Details: {error_detail}"
                except:
                    error_msg += f" - Status: {e.response.status_code} - Text: {e.response.text}"
            print(f"DEBUG ERROR: {error_msg}")
            raise Exception(error_msg)
    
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
    
    def delete_game(self, game_id: int) -> Dict:
        """Löscht ein Spiel"""
        return self._request("DELETE", f"/api/games/{game_id}")
    
    def get_game_players(self, game_id: int) -> List[Dict]:
        """Lädt Spieler eines Spiels"""
        return self._request("GET", f"/api/games/{game_id}/players")
    
    # Events
    def create_event(self, event_data: Dict) -> Dict:
        """Erstellt ein Event"""
        print(f"DEBUG: API Client: Erstelle Event via POST /api/events mit Daten: {event_data}")
        try:
            result = self._request("POST", "/api/events", json=event_data)
            print(f"DEBUG: API Client: Event erfolgreich erstellt: {result}")
            return result
        except Exception as e:
            print(f"DEBUG: API Client: Fehler beim Erstellen des Events: {e}")
            raise
    
    def get_game_events(self, game_id: int) -> List[Dict]:
        """Lädt alle Events eines Spiels"""
        return self._request("GET", f"/api/events/games/{game_id}")
    
    def undo_latest_event(self, game_id: int) -> Dict:
        """Macht letztes Event rückgängig"""
        return self._request("POST", f"/api/events/games/{game_id}/undo")
    
    def get_statistics(self, game_id: int) -> Dict:
        """Lädt Statistiken für ein Spiel"""
        return self._request("GET", f"/api/events/games/{game_id}/statistics")
    
    def save_narrative_summary(self, game_id: int, narrative_summary: str) -> Dict:
        """Speichert die narrative Zusammenfassung für ein Spiel"""
        return self._request("PUT", f"/api/games/{game_id}/narrative-summary", json={"narrative_summary": narrative_summary})
    
    def health_check(self) -> Dict:
        """Health-Check"""
        return self._request("GET", "/health")


# Globale Instanz
api_client = ApiClient()
