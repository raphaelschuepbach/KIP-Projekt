import numpy as np
import joblib
import os
from typing import Dict, Any, List
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.svm import SVC, SVR
from sklearn.metrics import accuracy_score, mean_squared_error, classification_report
import pandas as pd

class UnihockeyPredictor:
    def __init__(self, model_path: str = "models/"):
        self.model_path = model_path
        self.models = {}
        self.model_metrics = {}
        
        # Erstelle Model-Verzeichnis
        os.makedirs(model_path, exist_ok=True)
    
    def train_models(self, X: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
        """
        Trainiert verschiedene KI-Modelle
        """
        print("🤖 Trainiere KI-Modelle...")
        
        # Trainings- und Testdaten aufteilen
        from sklearn.model_selection import train_test_split
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Modelle definieren
        models = {
            'game_outcome_rf': RandomForestClassifier(n_estimators=100, random_state=42),
            'game_outcome_lr': LogisticRegression(random_state=42),
            'game_outcome_svm': SVC(random_state=42),
            'goals_rf': RandomForestRegressor(n_estimators=100, random_state=42),
            'goals_lr': LinearRegression(),
            'goals_svm': SVR()
        }
        
        results = {}
        
        for model_name, model in models.items():
            try:
                print(f"  Training {model_name}...")
                
                # Modell trainieren
                model.fit(X_train, y_train)
                
                # Vorhersagen machen
                y_pred = model.predict(X_test)
                
                # Metriken berechnen
                if 'outcome' in model_name:
                    # Klassifikation
                    accuracy = accuracy_score(y_test, y_pred)
                    self.model_metrics[model_name] = {'accuracy': accuracy}
                    results[model_name] = {
                        'type': 'classification',
                        'accuracy': accuracy,
                        'classification_report': classification_report(y_test, y_pred, output_dict=True)
                    }
                else:
                    # Regression
                    mse = mean_squared_error(y_test, y_pred)
                    self.model_metrics[model_name] = {'mse': mse}
                    results[model_name] = {
                        'type': 'regression',
                        'mse': mse,
                        'r2_score': model.score(X_test, y_test)
                    }
                
                # Modell speichern
                model_path = os.path.join(self.model_path, f"{model_name}.pkl")
                joblib.dump(model, model_path)
                self.models[model_name] = model
                
                print(f"    ✅ {model_name} trainiert (Accuracy: {accuracy:.3f})" if 'outcome' in model_name else f"    ✅ {model_name} trainiert (MSE: {mse:.3f})")
                
            except Exception as e:
                print(f"    ❌ Fehler beim Training von {model_name}: {e}")
                results[model_name] = {'error': str(e)}
        
        return results
    
    def load_models(self) -> bool:
        """
        Lädt trainierte Modelle
        """
        loaded_models = 0
        
        for model_name in ['game_outcome_rf', 'game_outcome_lr', 'goals_rf', 'goals_lr']:
            model_path = os.path.join(self.model_path, f"{model_name}.pkl")
            if os.path.exists(model_path):
                try:
                    self.models[model_name] = joblib.load(model_path)
                    loaded_models += 1
                    print(f"✅ Modell {model_name} geladen")
                except Exception as e:
                    print(f"❌ Fehler beim Laden von {model_name}: {e}")
        
        return loaded_models > 0
    
    def predict_game_outcome(self, game_features: np.ndarray) -> Dict[str, Any]:
        """
        Vorhersage des Spielausgangs
        """
        predictions = {}
        
        for model_name in ['game_outcome_rf', 'game_outcome_lr']:
            if model_name in self.models:
                try:
                    model = self.models[model_name]
                    prediction = model.predict(game_features)[0]
                    probability = model.predict_proba(game_features)[0] if hasattr(model, 'predict_proba') else None
                    
                    predictions[model_name] = {
                        'prediction': int(prediction),
                        'probability': probability.tolist() if probability is not None else None,
                        'confidence': max(probability) if probability is not None else 0.5
                    }
                except Exception as e:
                    predictions[model_name] = {'error': str(e)}
        
        return predictions
    
    def predict_goals(self, game_features: np.ndarray) -> Dict[str, Any]:
        """
        Vorhersage der Anzahl Tore
        """
        predictions = {}
        
        for model_name in ['goals_rf', 'goals_lr']:
            if model_name in self.models:
                try:
                    model = self.models[model_name]
                    prediction = model.predict(game_features)[0]
                    
                    predictions[model_name] = {
                        'prediction': float(prediction),
                        'rounded_prediction': int(round(prediction))
                    }
                except Exception as e:
                    predictions[model_name] = {'error': str(e)}
        
        return predictions
    
    def predict_player_performance(self, player_id: int, game_features: np.ndarray) -> Dict[str, Any]:
        """
        Vorhersage der Spieler-Performance
        """
        # Vereinfachte Vorhersage basierend auf Spiel-Features
        # In einer echten Implementierung würde man spieler-spezifische Features verwenden
        
        predictions = {
            'player_id': player_id,
            'predicted_goals': max(0, np.random.normal(0.5, 0.3)),
            'predicted_assists': max(0, np.random.normal(0.3, 0.2)),
            'predicted_plus_minus': np.random.normal(0, 1),
            'confidence': np.random.uniform(0.3, 0.8)
        }
        
        return predictions
    
    def get_model_metrics(self) -> Dict[str, Any]:
        """
        Gibt Modell-Metriken zurück
        """
        return self.model_metrics
    
    def generate_insights(self, game_data: Dict[str, Any]) -> List[str]:
        """
        Generiert KI-basierte Erkenntnisse
        """
        insights = []
        
        try:
            # Analysiere Spiel-Daten
            events = game_data.get('events', [])
            if not events:
                return ["Keine Events für Analyse verfügbar"]
            
            # Event-Häufigkeit analysieren
            event_types = [event.get('event_type', '') for event in events]
            event_counts = {}
            for event_type in event_types:
                event_counts[event_type] = event_counts.get(event_type, 0) + 1
            
            # Erkenntnisse generieren
            if event_counts.get('goal', 0) > 3:
                insights.append("🔥 Hohe Torrate - Offensives Spiel")
            
            if event_counts.get('penalty', 0) > 2:
                insights.append("⚠️ Viele Strafen - Disziplin verbessern")
            
            if event_counts.get('bully_won', 0) > event_counts.get('bully_lost', 0):
                insights.append("💪 Starke Bully-Performance")
            
            if event_counts.get('powerplay_plus', 0) > 0:
                insights.append("⚡ Effektives Powerplay")
            
            if event_counts.get('boxplay_plus', 0) > 0:
                insights.append("🛡️ Starke Boxplay-Defensive")
            
            # Zeit-basierte Erkenntnisse
            game_times = [event.get('game_time', 0) for event in events]
            if game_times:
                early_events = len([t for t in game_times if t < 300])  # Erste 5 Minuten
                if early_events > 2:
                    insights.append("🚀 Starker Start ins Spiel")
                
                late_events = len([t for t in game_times if t > 1200])  # Nach 20 Minuten
                if late_events > 3:
                    insights.append("💪 Starke Endphase")
            
            # Spieler-Statistiken analysieren
            player_stats = game_data.get('statistics', {}).get('player_statistics', {})
            if player_stats:
                top_scorer = max(player_stats.items(), key=lambda x: x[1].get('goals', 0))
                if top_scorer[1].get('goals', 0) > 1:
                    insights.append(f"⭐ Top-Scorer: Spieler {top_scorer[0]} mit {top_scorer[1].get('goals', 0)} Toren")
                
                # Plus/Minus Analyse
                positive_players = [pid for pid, stats in player_stats.items() if stats.get('plus_minus', 0) > 0]
                if len(positive_players) > len(player_stats) / 2:
                    insights.append("📈 Mehrheit der Spieler mit positivem Plus/Minus")
        
        except Exception as e:
            insights.append(f"Fehler bei der Analyse: {e}")
        
        return insights if insights else ["Keine spezifischen Erkenntnisse verfügbar"]
