#!/usr/bin/env python3
"""
Test-Script für die Unihockey Stats API
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Testet den Health-Check Endpoint"""
    print("🔍 Teste Health-Check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Health-Check erfolgreich")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Health-Check fehlgeschlagen: {response.status_code}")
    except Exception as e:
        print(f"❌ Health-Check Fehler: {e}")

def test_players():
    """Testet die Player-Endpoints"""
    print("\n🔍 Teste Player-Endpoints...")
    
    # Teste GET /api/players
    try:
        response = requests.get(f"{BASE_URL}/api/players")
        if response.status_code == 200:
            print("✅ GET /api/players erfolgreich")
            players = response.json()
            print(f"   Anzahl Spieler: {len(players)}")
        else:
            print(f"❌ GET /api/players fehlgeschlagen: {response.status_code}")
    except Exception as e:
        print(f"❌ GET /api/players Fehler: {e}")
    
    # Teste POST /api/players
    try:
        new_player = {
            "name": "Test Spieler",
            "role": "field_player"
        }
        response = requests.post(f"{BASE_URL}/api/players", json=new_player)
        if response.status_code == 200:
            print("✅ POST /api/players erfolgreich")
            player = response.json()
            print(f"   Erstellter Spieler: {player['name']} (ID: {player['id']})")
            return player['id']
        else:
            print(f"❌ POST /api/players fehlgeschlagen: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ POST /api/players Fehler: {e}")
    
    return None

def test_games():
    """Testet die Game-Endpoints"""
    print("\n🔍 Teste Game-Endpoints...")
    
    # Teste POST /api/games
    try:
        new_game = {
            "opponent_name": "Test Gegner",
            "game_date": "2024-01-15T20:00:00Z",
            "players": [
                {"player_id": 1, "line_number": 1},
                {"player_id": 2, "line_number": 2},
                {"player_id": 3, "line_number": 3}
            ]
        }
        response = requests.post(f"{BASE_URL}/api/games", json=new_game)
        if response.status_code == 200:
            print("✅ POST /api/games erfolgreich")
            game = response.json()
            print(f"   Erstelltes Spiel: {game['opponent_name']} (ID: {game['id']})")
            return game['id']
        else:
            print(f"❌ POST /api/games fehlgeschlagen: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ POST /api/games Fehler: {e}")
    
    return None

def test_events(game_id):
    """Testet die Event-Endpoints"""
    if not game_id:
        print("\n❌ Keine Game-ID für Event-Tests")
        return
    
    print(f"\n🔍 Teste Event-Endpoints für Game {game_id}...")
    
    # Teste POST /api/events
    try:
        new_event = {
            "game_id": game_id,
            "player_id": 1,
            "line_number": 1,
            "event_type": "goal",
            "game_time": 120
        }
        response = requests.post(f"{BASE_URL}/api/events", json=new_event)
        if response.status_code == 200:
            print("✅ POST /api/events erfolgreich")
            event = response.json()
            print(f"   Erstelltes Event: {event['event_type']} (ID: {event['id']})")
        else:
            print(f"❌ POST /api/events fehlgeschlagen: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ POST /api/events Fehler: {e}")
    
    # Teste GET /api/games/{game_id}/events
    try:
        response = requests.get(f"{BASE_URL}/api/games/{game_id}/events")
        if response.status_code == 200:
            print("✅ GET /api/games/{game_id}/events erfolgreich")
            events = response.json()
            print(f"   Anzahl Events: {len(events)}")
        else:
            print(f"❌ GET /api/games/{game_id}/events fehlgeschlagen: {response.status_code}")
    except Exception as e:
        print(f"❌ GET /api/games/{game_id}/events Fehler: {e}")
    
    # Teste GET /api/games/{game_id}/statistics
    try:
        response = requests.get(f"{BASE_URL}/api/games/{game_id}/statistics")
        if response.status_code == 200:
            print("✅ GET /api/games/{game_id}/statistics erfolgreich")
            stats = response.json()
            print(f"   Statistiken: {json.dumps(stats, indent=2)}")
        else:
            print(f"❌ GET /api/games/{game_id}/statistics fehlgeschlagen: {response.status_code}")
    except Exception as e:
        print(f"❌ GET /api/games/{game_id}/statistics Fehler: {e}")

def main():
    """Hauptfunktion"""
    print("🏒 Unihockey Stats API Test")
    print("=" * 40)
    
    # Warte kurz, damit der Server starten kann
    print("⏳ Warte 2 Sekunden...")
    time.sleep(2)
    
    test_health()
    player_id = test_players()
    game_id = test_games()
    test_events(game_id)
    
    print("\n✅ API-Tests abgeschlossen!")
    print(f"📚 Vollständige API-Dokumentation: {BASE_URL}/docs")

if __name__ == "__main__":
    main()
