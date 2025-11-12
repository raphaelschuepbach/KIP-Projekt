"""
Script zum Löschen aller Spiele aus der Datenbank
"""
import sys
import os
import requests

# Füge das Parent-Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config import settings

def delete_all_games():
    """Löscht alle Spiele aus der Datenbank"""
    base_url = settings.BACKEND_URL
    
    try:
        # Lösche alle Spiele über DELETE-Endpoint
        response = requests.delete(f"{base_url}/api/games/all")
        if response.status_code == 200:
            result = response.json()
            print(f"✓ {result.get('deleted_count', 0)} Spiele gelöscht")
            print(f"  {result.get('message', '')}")
        else:
            print(f"Fehler beim Löschen der Spiele: {response.status_code}")
            print(f"  {response.text}")
            
    except Exception as e:
        print(f"Fehler: {e}")

if __name__ == "__main__":
    delete_all_games()

