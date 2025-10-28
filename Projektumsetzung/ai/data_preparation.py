import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import joblib
import os

class UnihockeyDataPreparator:
    def __init__(self, model_path: str = "models/"):
        self.model_path = model_path
        self.scaler = StandardScaler()
        self.label_encoders = {}
        
        # Erstelle Model-Verzeichnis
        os.makedirs(model_path, exist_ok=True)
    
    def prepare_training_data(self, games_data: List[Dict[str, Any]]) -> Tuple[np.ndarray, np.ndarray]:
        """
        Bereitet Trainingsdaten für KI-Modelle vor
        """
        features = []
        targets = []
        
        for game in games_data:
            # Features extrahieren
            game_features = self._extract_game_features(game)
            if game_features is not None:
                features.append(game_features)
                
                # Targets extrahieren (z.B. Spielausgang)
                game_target = self._extract_game_target(game)
                if game_target is not None:
                    targets.append(game_target)
        
        if not features:
            raise ValueError("Keine gültigen Trainingsdaten gefunden")
        
        # In numpy arrays konvertieren
        X = np.array(features)
        y = np.array(targets)
        
        # Features normalisieren
        X_scaled = self.scaler.fit_transform(X)
        
        # Scaler speichern
        joblib.dump(self.scaler, os.path.join(self.model_path, "scaler.pkl"))
        
        return X_scaled, y
    
    def _extract_game_features(self, game: Dict[str, Any]) -> List[float]:
        """
        Extrahiert Features aus einem Spiel
        """
        try:
            features = []
            
            # Grundlegende Spiel-Informationen
            features.append(len(game.get('players', [])))  # Anzahl Spieler
            
            # Event-Statistiken
            events = game.get('events', [])
            if not events:
                return None
            
            # Event-Typen zählen
            event_counts = {}
            for event in events:
                event_type = event.get('event_type', '')
                event_counts[event_type] = event_counts.get(event_type, 0) + 1
            
            # Features für verschiedene Event-Typen
            features.extend([
                event_counts.get('goal', 0),
                event_counts.get('assist', 0),
                event_counts.get('plus', 0),
                event_counts.get('minus', 0),
                event_counts.get('penalty', 0),
                event_counts.get('bully_won', 0),
                event_counts.get('bully_lost', 0),
                event_counts.get('powerplay_plus', 0),
                event_counts.get('powerplay_minus', 0),
                event_counts.get('boxplay_plus', 0),
                event_counts.get('boxplay_minus', 0),
                event_counts.get('line_plus', 0),
                event_counts.get('line_minus', 0)
            ])
            
            # Zeit-basierte Features
            if events:
                game_times = [event.get('game_time', 0) for event in events]
                features.extend([
                    max(game_times),  # Maximale Spielzeit
                    np.mean(game_times),  # Durchschnittliche Spielzeit
                    len([t for t in game_times if t < 600]),  # Events in ersten 10 Minuten
                    len([t for t in game_times if 600 <= t < 1200]),  # Events in zweiten 10 Minuten
                    len([t for t in game_times if t >= 1200])  # Events nach 20 Minuten
                ])
            else:
                features.extend([0, 0, 0, 0, 0])
            
            # Spieler-spezifische Features
            player_stats = game.get('statistics', {}).get('player_statistics', {})
            if player_stats:
                total_goals = sum(stats.get('goals', 0) for stats in player_stats.values())
                total_assists = sum(stats.get('assists', 0) for stats in player_stats.values())
                total_plus_minus = sum(stats.get('plus_minus', 0) for stats in player_stats.values())
                
                features.extend([
                    total_goals,
                    total_assists,
                    total_plus_minus,
                    len(player_stats)  # Anzahl aktiver Spieler
                ])
            else:
                features.extend([0, 0, 0, 0])
            
            return features
            
        except Exception as e:
            print(f"Fehler beim Extrahieren der Features: {e}")
            return None
    
    def _extract_game_target(self, game: Dict[str, Any]) -> int:
        """
        Extrahiert das Target (Spielausgang) aus einem Spiel
        Für jetzt: Einfache Heuristik basierend auf Toren
        """
        try:
            events = game.get('events', [])
            if not events:
                return 0
            
            # Zähle Tore
            goals = len([e for e in events if e.get('event_type') == 'goal'])
            
            # Einfache Heuristik: Mehr als 2 Tore = Sieg
            return 1 if goals > 2 else 0
            
        except Exception as e:
            print(f"Fehler beim Extrahieren des Targets: {e}")
            return 0
    
    def prepare_prediction_data(self, game: Dict[str, Any]) -> np.ndarray:
        """
        Bereitet Daten für Vorhersagen vor
        """
        features = self._extract_game_features(game)
        if features is None:
            raise ValueError("Keine gültigen Features für Vorhersage gefunden")
        
        # In numpy array konvertieren und skalieren
        X = np.array([features])
        
        # Scaler laden falls vorhanden
        scaler_path = os.path.join(self.model_path, "scaler.pkl")
        if os.path.exists(scaler_path):
            scaler = joblib.load(scaler_path)
            X_scaled = scaler.transform(X)
        else:
            X_scaled = X
        
        return X_scaled
