"""
Skript zum manuellen Training der ML-Modelle
"""
import sys
import os

# Füge das Dashboard-Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.api_client import api_client
from ml.prediction_model import prediction_model


def train_models():
    """Trainiert alle ML-Modelle mit aktuellen Spiel-Daten"""
    print("=" * 60)
    print("ML-Modell Training")
    print("=" * 60)
    
    try:
        # Hole alle Spiele
        all_games = api_client.get_games()
        finished_games = [g for g in all_games if g.get("status") == "finished"]
        
        print(f"\nGefundene Spiele:")
        print(f"  - Gesamt: {len(all_games)}")
        print(f"  - Beendet: {len(finished_games)}")
        
        if len(finished_games) < 1:
            print("\n❌ Keine beendeten Spiele gefunden. Mindestens 1 Spiel benötigt für Hauptmodell.")
            return False
        
        if len(finished_games) < 2:
            print("\n⚠️  Nur 1 beendetes Spiel gefunden.")
            print("   Event-Modell benötigt mindestens 2 beendete Spiele.")
        
        # Trainiere Hauptmodell (Siegwahrscheinlichkeit)
        print("\n" + "-" * 60)
        print("Training Hauptmodell (Siegwahrscheinlichkeit)...")
        print("-" * 60)
        
        if prediction_model.model is None:
            success = prediction_model._train_model(all_games, api_client)
            if success:
                print("✅ Hauptmodell erfolgreich trainiert!")
            else:
                print("❌ Fehler beim Training des Hauptmodells")
                return False
        else:
            print("ℹ️  Hauptmodell existiert bereits. Überspringe Training.")
            print("   (Verwende Online Learning für Updates)")
        
        # Trainiere Event-Modell (nächstes Event)
        if len(finished_games) >= 2:
            print("\n" + "-" * 60)
            print("Training Event-Modell (nächstes Event)...")
            print("-" * 60)
            
            if prediction_model.next_event_model is None:
                prediction_model._train_next_event_model(all_games, api_client)
                if prediction_model.next_event_model:
                    print("✅ Event-Modell erfolgreich trainiert!")
                else:
                    print("⚠️  Event-Modell konnte nicht trainiert werden (zu wenig Daten)")
            else:
                print("ℹ️  Event-Modell existiert bereits.")
                print("   Möchten Sie es neu trainieren? (j/n): ", end="")
                response = input().strip().lower()
                if response == 'j' or response == 'y':
                    # Lösche altes Modell
                    import pathlib
                    model_path = pathlib.Path(prediction_model.model_path).parent / "next_event_model.pkl"
                    if model_path.exists():
                        model_path.unlink()
                    prediction_model.next_event_model = None
                    prediction_model.next_event_label_encoder = None
                    
                    # Trainiere neu
                    prediction_model._train_next_event_model(all_games, api_client)
                    if prediction_model.next_event_model:
                        print("✅ Event-Modell erfolgreich neu trainiert!")
                    else:
                        print("⚠️  Event-Modell konnte nicht trainiert werden")
        else:
            print("\n⚠️  Event-Modell benötigt mindestens 2 beendete Spiele.")
            print(f"   Aktuell: {len(finished_games)} beendete Spiele")
        
        # Zeige Modell-Status
        print("\n" + "=" * 60)
        print("Modell-Status:")
        print("=" * 60)
        print(f"  Hauptmodell: {'✅ Trainiert' if prediction_model.model else '❌ Nicht trainiert'}")
        print(f"  Event-Modell: {'✅ Trainiert' if prediction_model.next_event_model else '❌ Nicht trainiert'}")
        print(f"  Linien-Modell: {'✅ Trainiert' if prediction_model.line_performance_model else 'ℹ️  Verwendet historische Daten'}")
        
        print("\n✅ Training abgeschlossen!")
        return True
        
    except Exception as e:
        print(f"\n❌ Fehler beim Training: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = train_models()
    sys.exit(0 if success else 1)

