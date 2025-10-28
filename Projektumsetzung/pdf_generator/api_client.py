import requests
import json
from typing import List, Dict, Any, Optional
from config import BACKEND_URL

class UnihockeyPDFAPIClient:
    def __init__(self, base_url: str = BACKEND_URL):
        self.base_url = base_url
        self.session = requests.Session()
    
    def get_game_details(self, game_id: int) -> Optional[Dict[str, Any]]:
        """Lädt vollständige Spiel-Details für PDF-Export"""
        try:
            # Spiel-Details laden
            game_response = self.session.get(f"{self.base_url}/api/games/{game_id}")
            game_response.raise_for_status()
            game_details = game_response.json()
            
            # Events laden
            events_response = self.session.get(f"{self.base_url}/api/games/{game_id}/events")
            events_response.raise_for_status()
            events = events_response.json()
            
            # Statistiken laden
            stats_response = self.session.get(f"{self.base_url}/api/games/{game_id}/statistics")
            stats_response.raise_for_status()
            statistics = stats_response.json()
            
            # Spieler laden
            players_response = self.session.get(f"{self.base_url}/api/players")
            players_response.raise_for_status()
            players = players_response.json()
            
            # Spieler-Mapping erstellen
            player_map = {p['id']: p for p in players}
            
            # Kombinierte Daten
            combined_data = {
                **game_details,
                'events': events,
                'statistics': statistics,
                'player_map': player_map
            }
            
            return combined_data
            
        except Exception as e:
            print(f"Fehler beim Laden der Spiel-Details: {e}")
            return None
    
    def get_all_games(self) -> List[Dict[str, Any]]:
        """Lädt alle Spiele für Übersicht"""
        try:
            response = self.session.get(f"{self.base_url}/api/games")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Fehler beim Laden der Spiele: {e}")
            return []
