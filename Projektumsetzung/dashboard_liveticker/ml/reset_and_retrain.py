"""
Script zum Zurücksetzen und Neu-Trainieren des ML-Modells
"""
import sys
from pathlib import Path

# Füge das Dashboard-Verzeichnis zum Pfad hinzu
dashboard_path = Path(__file__).parent.parent
sys.path.insert(0, str(dashboard_path))

from services.api_client import api_client
from ml.prediction_model import PredictionModel

def reset_models():
    """Löscht alle Modell-Dateien"""
    ml_dir = Path(__file__).parent
    
    model_files = [
        "model.pkl",
        "next_event_model.pkl",
        "next_event_player_model.pkl",
        "line_performance_model.pkl",
        "trained_games.json",
        "predictions_history.json",
        "accuracy_history.json"
    ]
    
    deleted = []
    for file_name in model_files:
        file_path = ml_dir / file_name
        if file_path.exists():
            file_path.unlink()
            deleted.append(file_name)
            print(f"✅ Gelöscht: {file_name}")
        else:
            print(f"ℹ️  Nicht gefunden: {file_name}")
    
    return deleted

def retrain_models():
    """Trainiert das Modell neu mit allen beendeten Spielen"""
    print("\n" + "="*60)
    print("🚀 Starte Neu-Training des ML-Modells...")
    print("="*60 + "\n")
    
    # Erstelle neue Modell-Instanz (ohne geladene Modelle)
    prediction_model = PredictionModel()
    
    # Hole alle Spiele
    try:
        all_games = api_client.get_games()
        finished_games = [g for g in all_games if g.get("status") == "finished"]
        
        print(f"📊 Gefunden: {len(all_games)} Spiele total, {len(finished_games)} beendet\n")
        
        # Debug: Zeige Spiel-Daten
        for game in finished_games:
            print(f"🔍 Spiel {game.get('id')}:")
            print(f"   Keys: {list(game.keys())}")
            if 'players' in game:
                print(f"   players: {game.get('players')}")
            if 'game_players' in game:
                print(f"   game_players: {game.get('game_players')}")
            # Versuche Spieler über API zu holen
            try:
                game_detail = api_client.get_game(game.get('id'))
                if 'players' in game_detail:
                    print(f"   players (via get_game): {game_detail.get('players')}")
                if 'game_players' in game_detail:
                    print(f"   game_players (via get_game): {game_detail.get('game_players')}")
            except Exception as e:
                print(f"   Fehler beim Laden: {e}")
            print()
        
        if len(finished_games) < 1:
            print("⚠️  Keine beendeten Spiele gefunden. Training nicht möglich.")
            return False
        
        # Trainiere Modell
        print("🔄 Trainiere Hauptmodell...")
        success = prediction_model._train_model(all_games, api_client)
        
        if success:
            # Markiere alle beendeten Spiele als trainiert
            prediction_model.trained_game_ids.update([g["id"] for g in finished_games])
            prediction_model._save_trained_games()
            print(f"✅ Hauptmodell trainiert mit {len(finished_games)} Spielen")
            
            # Trainiere Event-Modell wenn genug Daten vorhanden
            if len(finished_games) >= 2:
                print("\n🔄 Trainiere Event-Modell...")
                prediction_model._train_next_event_model(all_games, api_client)
                
                # Trainiere Linien-Performance-Modell
                print("\n🔄 Trainiere Linien-Performance-Modell...")
                prediction_model._train_line_performance_model(all_games, api_client)
            
            print("\n" + "="*60)
            print("✅ Training erfolgreich abgeschlossen!")
            print("="*60)
            return True
        else:
            print("❌ Training fehlgeschlagen")
            return False
            
    except Exception as e:
        print(f"❌ Fehler beim Training: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("="*60)
    print("🔄 Zurücksetzen und Neu-Training des ML-Modells")
    print("="*60 + "\n")
    
    # 1. Lösche alle Modell-Dateien
    print("📁 Lösche Modell-Dateien...")
    deleted = reset_models()
    
    if not deleted:
        print("⚠️  Keine Modell-Dateien gefunden zum Löschen.")
    
    print("\n")
    
    # 2. Trainiere Modell neu
    retrain_models()

