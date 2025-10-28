import requests
import json
from typing import List, Dict, Any, Optional
from config import BACKEND_URL

class UnihockeyAIIntegration:
    def __init__(self, base_url: str = BACKEND_URL):
        self.base_url = base_url
        self.session = requests.Session()
    
    def get_training_data(self) -> List[Dict[str, Any]]:
        """
        Lädt Trainingsdaten vom Backend
        """
        try:
            # Alle Spiele laden
            response = self.session.get(f"{self.base_url}/api/games")
            response.raise_for_status()
            games = response.json()
            
            # Für jedes Spiel die Details und Events laden
            training_data = []
            for game in games:
                try:
                    # Spiel-Details laden
                    game_response = self.session.get(f"{self.base_url}/api/games/{game['id']}")
                    game_response.raise_for_status()
                    game_details = game_response.json()
                    
                    # Events laden
                    events_response = self.session.get(f"{self.base_url}/api/games/{game['id']}/events")
                    events_response.raise_for_status()
                    events = events_response.json()
                    
                    # Statistiken laden
                    stats_response = self.session.get(f"{self.base_url}/api/games/{game['id']}/statistics")
                    stats_response.raise_for_status()
                    statistics = stats_response.json()
                    
                    # Kombinierte Daten
                    combined_data = {
                        **game_details,
                        'events': events,
                        'statistics': statistics
                    }
                    
                    training_data.append(combined_data)
                    
                except Exception as e:
                    print(f"Fehler beim Laden von Spiel {game['id']}: {e}")
                    continue
            
            return training_data
            
        except Exception as e:
            print(f"Fehler beim Laden der Trainingsdaten: {e}")
            return []
    
    def get_game_for_prediction(self, game_id: int) -> Optional[Dict[str, Any]]:
        """
        Lädt ein spezifisches Spiel für Vorhersagen
        """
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
            
            # Kombinierte Daten
            combined_data = {
                **game_details,
                'events': events,
                'statistics': statistics
            }
            
            return combined_data
            
        except Exception as e:
            print(f"Fehler beim Laden von Spiel {game_id}: {e}")
            return None
    
    def send_prediction_to_dashboard(self, game_id: int, predictions: Dict[str, Any]) -> bool:
        """
        Sendet Vorhersagen an das Dashboard (WebSocket oder API)
        """
        try:
            # Hier könnte man die Vorhersagen über WebSocket oder API an das Dashboard senden
            # Für jetzt nur Logging
            print(f"Vorhersagen für Spiel {game_id}: {json.dumps(predictions, indent=2)}")
            return True
            
        except Exception as e:
            print(f"Fehler beim Senden der Vorhersagen: {e}")
            return False
