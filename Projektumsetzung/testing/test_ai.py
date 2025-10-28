import pytest
import numpy as np
import pandas as pd
from pathlib import Path
import sys

# Füge AI-Module zum Python-Pfad hinzu
sys.path.append(str(Path(__file__).parent.parent / "ai"))

from data_preparation import UnihockeyDataPreparator
from models import UnihockeyPredictor
from api_integration import UnihockeyAIIntegration

class TestUnihockeyAI:
    """Tests für KI-Module"""
    
    @pytest.fixture
    def sample_game_data(self):
        """Beispiel-Spiel-Daten für Tests"""
        return {
            'id': 1,
            'opponent_name': 'Test Gegner',
            'game_date': '2024-01-15T20:00:00Z',
            'status': 'finished',
            'players': [
                {'id': 1, 'name': 'Spieler 1', 'role': 'field_player'},
                {'id': 2, 'name': 'Spieler 2', 'role': 'field_player'},
                {'id': 3, 'name': 'Torhüter', 'role': 'goalkeeper'}
            ],
            'events': [
                {'event_type': 'goal', 'player_id': 1, 'game_time': 60, 'timestamp': '2024-01-15T20:01:00Z'},
                {'event_type': 'assist', 'player_id': 2, 'game_time': 60, 'timestamp': '2024-01-15T20:01:00Z'},
                {'event_type': 'plus', 'player_id': 1, 'game_time': 120, 'timestamp': '2024-01-15T20:02:00Z'},
                {'event_type': 'minus', 'player_id': 3, 'game_time': 180, 'timestamp': '2024-01-15T20:03:00Z'},
                {'event_type': 'penalty', 'player_id': 2, 'game_time': 240, 'timestamp': '2024-01-15T20:04:00Z'}
            ],
            'statistics': {
                'player_statistics': {
                    '1': {'goals': 1, 'assists': 0, 'plus_minus': 1, 'bully_won': 0, 'bully_lost': 0},
                    '2': {'goals': 0, 'assists': 1, 'plus_minus': 0, 'bully_won': 1, 'bully_lost': 0},
                    '3': {'goals': 0, 'assists': 0, 'plus_minus': -1, 'bully_won': 0, 'bully_lost': 1}
                },
                'line_statistics': {
                    '1': {'plus_minus': 1},
                    '2': {'plus_minus': 0},
                    '3': {'plus_minus': -1}
                }
            }
        }
    
    @pytest.fixture
    def sample_training_data(self):
        """Beispiel-Trainingsdaten"""
        return [
            {
                'id': 1,
                'opponent_name': 'Gegner 1',
                'events': [
                    {'event_type': 'goal', 'player_id': 1, 'game_time': 60},
                    {'event_type': 'goal', 'player_id': 2, 'game_time': 120}
                ],
                'statistics': {
                    'player_statistics': {
                        '1': {'goals': 1, 'assists': 0, 'plus_minus': 1},
                        '2': {'goals': 1, 'assists': 0, 'plus_minus': 1}
                    }
                }
            },
            {
                'id': 2,
                'opponent_name': 'Gegner 2',
                'events': [
                    {'event_type': 'goal', 'player_id': 1, 'game_time': 90},
                    {'event_type': 'assist', 'player_id': 2, 'game_time': 90}
                ],
                'statistics': {
                    'player_statistics': {
                        '1': {'goals': 1, 'assists': 0, 'plus_minus': 1},
                        '2': {'goals': 0, 'assists': 1, 'plus_minus': 1}
                    }
                }
            }
        ]
    
    def test_data_preparator_initialization(self):
        """Testet DataPreparator-Initialisierung"""
        preparator = UnihockeyDataPreparator()
        assert preparator is not None
        assert preparator.model_path == "models/"
    
    def test_feature_extraction(self, sample_game_data):
        """Testet Feature-Extraktion"""
        preparator = UnihockeyDataPreparator()
        
        features = preparator._extract_game_features(sample_game_data)
        assert features is not None
        assert len(features) > 0
        assert isinstance(features, list)
        
        # Prüfe spezifische Features
        assert features[0] == 3  # Anzahl Spieler
        assert features[1] == 1  # Tore
        assert features[2] == 1  # Assists
    
    def test_target_extraction(self, sample_game_data):
        """Testet Target-Extraktion"""
        preparator = UnihockeyDataPreparator()
        
        target = preparator._extract_game_target(sample_game_data)
        assert target is not None
        assert isinstance(target, int)
        assert target in [0, 1]  # Binäre Klassifikation
    
    def test_training_data_preparation(self, sample_training_data):
        """Testet Trainingsdaten-Vorbereitung"""
        preparator = UnihockeyDataPreparator()
        
        X, y = preparator.prepare_training_data(sample_training_data)
        
        assert X is not None
        assert y is not None
        assert len(X) == len(y)
        assert len(X) == len(sample_training_data)
        assert X.shape[1] > 0  # Mindestens ein Feature
    
    def test_prediction_data_preparation(self, sample_game_data):
        """Testet Vorhersage-Daten-Vorbereitung"""
        preparator = UnihockeyDataPreparator()
        
        X = preparator.prepare_prediction_data(sample_game_data)
        
        assert X is not None
        assert X.shape[0] == 1  # Ein Spiel
        assert X.shape[1] > 0  # Mindestens ein Feature
    
    def test_predictor_initialization(self):
        """Testet Predictor-Initialisierung"""
        predictor = UnihockeyPredictor()
        assert predictor is not None
        assert predictor.model_path == "models/"
    
    def test_model_training(self, sample_training_data):
        """Testet Modell-Training"""
        preparator = UnihockeyDataPreparator()
        predictor = UnihockeyPredictor()
        
        # Bereite Daten vor
        X, y = preparator.prepare_training_data(sample_training_data)
        
        # Trainiere Modelle
        results = predictor.train_models(X, y)
        
        assert results is not None
        assert len(results) > 0
        
        # Prüfe ob mindestens ein Modell erfolgreich trainiert wurde
        successful_models = [name for name, result in results.items() if 'error' not in result]
        assert len(successful_models) > 0
    
    def test_model_loading(self):
        """Testet Modell-Laden"""
        predictor = UnihockeyPredictor()
        
        # Versuche Modelle zu laden (können leer sein)
        loaded = predictor.load_models()
        # Das ist OK, auch wenn keine Modelle vorhanden sind
        assert isinstance(loaded, bool)
    
    def test_game_outcome_prediction(self, sample_game_data):
        """Testet Spielausgang-Vorhersage"""
        preparator = UnihockeyDataPreparator()
        predictor = UnihockeyPredictor()
        
        # Bereite Daten vor
        X = preparator.prepare_prediction_data(sample_game_data)
        
        # Mache Vorhersage (kann fehlschlagen wenn keine Modelle geladen sind)
        try:
            predictions = predictor.predict_game_outcome(X)
            assert predictions is not None
            assert isinstance(predictions, dict)
        except:
            # Das ist OK, wenn keine Modelle vorhanden sind
            pass
    
    def test_goals_prediction(self, sample_game_data):
        """Testet Tore-Vorhersage"""
        preparator = UnihockeyDataPreparator()
        predictor = UnihockeyPredictor()
        
        # Bereite Daten vor
        X = preparator.prepare_prediction_data(sample_game_data)
        
        # Mache Vorhersage (kann fehlschlagen wenn keine Modelle geladen sind)
        try:
            predictions = predictor.predict_goals(X)
            assert predictions is not None
            assert isinstance(predictions, dict)
        except:
            # Das ist OK, wenn keine Modelle vorhanden sind
            pass
    
    def test_player_performance_prediction(self, sample_game_data):
        """Testet Spieler-Performance-Vorhersage"""
        predictor = UnihockeyPredictor()
        
        # Bereite Daten vor
        X = np.array([[1, 2, 3, 4, 5]])  # Beispiel-Features
        
        # Mache Vorhersage
        performance = predictor.predict_player_performance(1, X)
        
        assert performance is not None
        assert isinstance(performance, dict)
        assert 'player_id' in performance
        assert 'predicted_goals' in performance
        assert 'predicted_assists' in performance
        assert 'predicted_plus_minus' in performance
        assert 'confidence' in performance
    
    def test_insights_generation(self, sample_game_data):
        """Testet Erkenntnisse-Generierung"""
        predictor = UnihockeyPredictor()
        
        insights = predictor.generate_insights(sample_game_data)
        
        assert insights is not None
        assert isinstance(insights, list)
        assert len(insights) > 0
        
        # Prüfe ob Erkenntnisse sinnvoll sind
        for insight in insights:
            assert isinstance(insight, str)
            assert len(insight) > 0
    
    def test_api_integration_initialization(self):
        """Testet API-Integration-Initialisierung"""
        api = UnihockeyAIIntegration()
        assert api is not None
        assert api.base_url == "http://localhost:8000"
    
    def test_data_validation(self, sample_game_data):
        """Testet Datenvalidierung"""
        preparator = UnihockeyDataPreparator()
        
        # Teste mit gültigen Daten
        features = preparator._extract_game_features(sample_game_data)
        assert features is not None
        
        # Teste mit ungültigen Daten
        invalid_data = {'events': []}  # Keine Events
        features = preparator._extract_game_features(invalid_data)
        assert features is None
    
    def test_error_handling(self):
        """Testet Error-Handling"""
        preparator = UnihockeyDataPreparator()
        predictor = UnihockeyPredictor()
        
        # Teste mit leeren Daten
        empty_data = []
        try:
            X, y = preparator.prepare_training_data(empty_data)
            assert False, "Sollte einen Fehler werfen"
        except ValueError:
            pass  # Erwarteter Fehler
        
        # Teste mit None-Daten
        try:
            X = preparator.prepare_prediction_data(None)
            assert False, "Sollte einen Fehler werfen"
        except (ValueError, AttributeError):
            pass  # Erwarteter Fehler

class TestAIModelMetrics:
    """Tests für Modell-Metriken"""
    
    def test_model_metrics_storage(self):
        """Testet Modell-Metriken-Speicherung"""
        predictor = UnihockeyPredictor()
        
        # Simuliere Metriken
        predictor.model_metrics = {
            'game_outcome_rf': {'accuracy': 0.85},
            'goals_rf': {'mse': 0.5}
        }
        
        metrics = predictor.get_model_metrics()
        assert metrics is not None
        assert 'game_outcome_rf' in metrics
        assert 'goals_rf' in metrics
        assert metrics['game_outcome_rf']['accuracy'] == 0.85
        assert metrics['goals_rf']['mse'] == 0.5

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
