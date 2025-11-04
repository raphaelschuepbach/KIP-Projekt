"""
ML-Modell für Vorhersagen
"""
import joblib
import numpy as np
from typing import Dict, Any, Optional, List
from pathlib import Path
from config import settings as config_settings
from ml.feature_engineering import extract_features


class PredictionModel:
    def __init__(self, model_path: str = None):
        self.model_path = model_path or config_settings.ML_MODEL_PATH
        self.model = None
        self.feature_names = [
            'current_score_diff', 'time_elapsed', 'time_remaining',
            'shots_on_goal', 'assists', 'penalties',
            'bully_won', 'bully_lost',
            'powerplay_opportunities', 'boxplay_opportunities',
            'total_plus', 'total_minus', 'plus_minus_diff',
            'momentum', 'player_performance'
        ]
        self._load_model()
    
    def _load_model(self):
        """Lädt trainiertes Modell"""
        model_file = Path(self.model_path)
        if model_file.exists():
            try:
                self.model = joblib.load(self.model_path)
            except Exception as e:
                print(f"Fehler beim Laden des Modells: {e}")
                self.model = None
        else:
            print(f"Modell nicht gefunden: {self.model_path}. Verwende Dummy-Modell.")
            self.model = None
    
    def predict(self, game_data: Dict, events: List[Dict]) -> Dict[str, Any]:
        """Macht Vorhersagen für ein Spiel"""
        # Extrahiere Features
        features = extract_features(game_data, events)
        
        # Konvertiere zu Feature-Vektor
        feature_vector = np.array([features.get(name, 0) for name in self.feature_names]).reshape(1, -1)
        
        if self.model is None:
            # Dummy-Vorhersagen wenn kein Modell vorhanden
            return self._dummy_predictions(features)
        
        try:
            # Vorhersage mit Modell
            predictions = self.model.predict_proba(feature_vector)[0]
            
            # Annahme: Binary Classification (Sieg/Niederlage)
            win_probability = float(predictions[1] if len(predictions) > 1 else 0.5)
            
            return {
                'win_probability': win_probability * 100,
                'lose_probability': (1 - win_probability) * 100,
                'confidence': abs(win_probability - 0.5) * 200,  # 0-100%
                'features': features
            }
        except Exception as e:
            print(f"Fehler bei Vorhersage: {e}")
            return self._dummy_predictions(features)
    
    def _dummy_predictions(self, features: Dict) -> Dict[str, Any]:
        """Dummy-Vorhersagen basierend auf Features"""
        # Einfache Heuristik
        score_diff = features.get('current_score_diff', 0)
        time_elapsed = features.get('time_elapsed', 0.5)
        momentum = features.get('momentum', 0)
        
        # Basierend auf Score-Diff und Momentum
        base_probability = 0.5
        if score_diff > 0:
            base_probability += 0.2
        if score_diff < 0:
            base_probability -= 0.2
        
        if momentum > 0:
            base_probability += 0.1
        if momentum < 0:
            base_probability -= 0.1
        
        # Zeit-Faktor (später im Spiel = weniger Änderung)
        time_factor = 1.0 - (time_elapsed * 0.3)
        win_probability = max(0.1, min(0.9, base_probability * time_factor))
        
        return {
            'win_probability': win_probability * 100,
            'lose_probability': (1 - win_probability) * 100,
            'confidence': abs(win_probability - 0.5) * 200,
            'features': features,
            'note': 'Dummy-Vorhersage (Modell nicht trainiert)'
        }


# Globale Instanz
prediction_model = PredictionModel()

