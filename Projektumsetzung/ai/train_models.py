#!/usr/bin/env python3
"""
Trainings-Script für KI-Modelle
"""
import sys
import os
from pathlib import Path

# Füge das aktuelle Verzeichnis zum Python-Pfad hinzu
sys.path.append(str(Path(__file__).parent))

from data_preparation import UnihockeyDataPreparator
from models import UnihockeyPredictor
from api_integration import UnihockeyAIIntegration

def main():
    print("🤖 Unihockey KI-Modell Training")
    print("=" * 40)
    
    # API-Integration
    api = UnihockeyAIIntegration()
    
    # Trainingsdaten laden
    print("📊 Lade Trainingsdaten...")
    training_data = api.get_training_data()
    
    if not training_data:
        print("❌ Keine Trainingsdaten gefunden")
        print("Stellen Sie sicher, dass das Backend läuft und Spiele vorhanden sind")
        return
    
    print(f"✅ {len(training_data)} Spiele für Training geladen")
    
    # Daten vorbereiten
    print("🔧 Bereite Daten vor...")
    preparator = UnihockeyDataPreparator()
    
    try:
        X, y = preparator.prepare_training_data(training_data)
        print(f"✅ Features: {X.shape}, Targets: {y.shape}")
    except Exception as e:
        print(f"❌ Fehler bei der Datenvorbereitung: {e}")
        return
    
    # Modelle trainieren
    print("🚀 Trainiere Modelle...")
    predictor = UnihockeyPredictor()
    
    try:
        results = predictor.train_models(X, y)
        
        print("\n📈 Trainingsergebnisse:")
        for model_name, result in results.items():
            if 'error' in result:
                print(f"  ❌ {model_name}: {result['error']}")
            else:
                if result['type'] == 'classification':
                    print(f"  ✅ {model_name}: Accuracy = {result['accuracy']:.3f}")
                else:
                    print(f"  ✅ {model_name}: MSE = {result['mse']:.3f}, R² = {result['r2_score']:.3f}")
        
        print("\n🎉 Training abgeschlossen!")
        print("Modelle wurden in 'models/' gespeichert")
        
    except Exception as e:
        print(f"❌ Fehler beim Training: {e}")

if __name__ == "__main__":
    main()
