#!/usr/bin/env python3
"""
Vorhersage-Script für KI-Modelle
"""
import sys
import os
import json
from pathlib import Path

# Füge das aktuelle Verzeichnis zum Python-Pfad hinzu
sys.path.append(str(Path(__file__).parent))

from data_preparation import UnihockeyDataPreparator
from models import UnihockeyPredictor
from api_integration import UnihockeyAIIntegration

def main():
    print("🔮 Unihockey KI-Vorhersagen")
    print("=" * 40)
    
    # Kommandozeilen-Argumente
    if len(sys.argv) < 2:
        print("Verwendung: python predict.py <game_id>")
        print("Beispiel: python predict.py 1")
        return
    
    try:
        game_id = int(sys.argv[1])
    except ValueError:
        print("❌ Ungültige Game-ID. Bitte geben Sie eine Zahl ein.")
        return
    
    # API-Integration
    api = UnihockeyAIIntegration()
    
    # Spiel-Daten laden
    print(f"📊 Lade Spiel {game_id}...")
    game_data = api.get_game_for_prediction(game_id)
    
    if not game_data:
        print(f"❌ Spiel {game_id} nicht gefunden")
        return
    
    print(f"✅ Spiel geladen: {game_data.get('opponent_name', 'Unbekannt')}")
    
    # Modelle laden
    print("🤖 Lade trainierte Modelle...")
    predictor = UnihockeyPredictor()
    
    if not predictor.load_models():
        print("❌ Keine trainierten Modelle gefunden")
        print("Führen Sie zuerst 'python train_models.py' aus")
        return
    
    print("✅ Modelle geladen")
    
    # Daten vorbereiten
    print("🔧 Bereite Daten für Vorhersage vor...")
    preparator = UnihockeyDataPreparator()
    
    try:
        X = preparator.prepare_prediction_data(game_data)
        print(f"✅ Features vorbereitet: {X.shape}")
    except Exception as e:
        print(f"❌ Fehler bei der Datenvorbereitung: {e}")
        return
    
    # Vorhersagen machen
    print("🔮 Mache Vorhersagen...")
    
    # Spielausgang vorhersagen
    outcome_predictions = predictor.predict_game_outcome(X)
    print("\n📊 Spielausgang-Vorhersagen:")
    for model_name, prediction in outcome_predictions.items():
        if 'error' in prediction:
            print(f"  ❌ {model_name}: {prediction['error']}")
        else:
            outcome = "Sieg" if prediction['prediction'] == 1 else "Niederlage"
            confidence = prediction['confidence']
            print(f"  ✅ {model_name}: {outcome} (Confidence: {confidence:.3f})")
    
    # Tore vorhersagen
    goals_predictions = predictor.predict_goals(X)
    print("\n⚽ Tore-Vorhersagen:")
    for model_name, prediction in goals_predictions.items():
        if 'error' in prediction:
            print(f"  ❌ {model_name}: {prediction['error']}")
        else:
            goals = prediction['rounded_prediction']
            print(f"  ✅ {model_name}: {goals} Tore")
    
    # Spieler-Performance vorhersagen
    print("\n👥 Spieler-Performance-Vorhersagen:")
    player_stats = game_data.get('statistics', {}).get('player_statistics', {})
    for player_id in list(player_stats.keys())[:3]:  # Erste 3 Spieler
        performance = predictor.predict_player_performance(player_id, X)
        print(f"  Spieler {player_id}: {performance['predicted_goals']:.1f} Tore, "
              f"{performance['predicted_assists']:.1f} Assists, "
              f"{performance['predicted_plus_minus']:+.1f} Plus/Minus")
    
    # Erkenntnisse generieren
    print("\n💡 KI-Erkenntnisse:")
    insights = predictor.generate_insights(game_data)
    for insight in insights:
        print(f"  • {insight}")
    
    # Ergebnisse speichern
    results = {
        'game_id': game_id,
        'game_name': game_data.get('opponent_name', 'Unbekannt'),
        'outcome_predictions': outcome_predictions,
        'goals_predictions': goals_predictions,
        'insights': insights
    }
    
    output_file = f"predictions_game_{game_id}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Ergebnisse gespeichert in: {output_file}")

if __name__ == "__main__":
    main()
