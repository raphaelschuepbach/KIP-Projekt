"""
Script zum kompletten Zurücksetzen: Löscht alle Spiele und Modell-Daten
"""
import sys
from pathlib import Path

# Füge das Dashboard-Verzeichnis zum Pfad hinzu
dashboard_path = Path(__file__).parent.parent
sys.path.insert(0, str(dashboard_path))

from services.api_client import api_client

def delete_all_games():
    """Löscht alle Spiele"""
    try:
        all_games = api_client.get_games()
        print(f"📊 Gefunden: {len(all_games)} Spiele")
        
        deleted = 0
        for game in all_games:
            try:
                api_client.delete_game(game["id"])
                deleted += 1
                print(f"✅ Spiel {game.get('id')} gelöscht")
            except Exception as e:
                print(f"⚠️  Fehler beim Löschen von Spiel {game.get('id')}: {e}")
        
        print(f"\n✅ {deleted} Spiele gelöscht")
        return deleted
    except Exception as e:
        print(f"❌ Fehler beim Löschen der Spiele: {e}")
        import traceback
        traceback.print_exc()
        return 0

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

if __name__ == "__main__":
    print("="*60)
    print("🔄 Komplettes Zurücksetzen: Spiele + Modell-Daten")
    print("="*60 + "\n")
    
    # 1. Lösche alle Spiele
    print("📁 Lösche alle Spiele...")
    deleted_games = delete_all_games()
    
    print("\n")
    
    # 2. Lösche Modell-Dateien
    print("📁 Lösche Modell-Dateien...")
    deleted_models = reset_models()
    
    print("\n" + "="*60)
    print("✅ Zurücksetzen abgeschlossen!")
    print(f"   {deleted_games} Spiele gelöscht")
    print(f"   {len(deleted_models)} Modell-Dateien gelöscht")
    print("="*60)
    print("\n💡 Starte jetzt die App neu und erstelle neue Spiele.")
    print("   Das Modell wird automatisch trainiert, sobald Spiele beendet sind.")

