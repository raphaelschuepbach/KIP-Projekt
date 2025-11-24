"""
ML-Modell für Vorhersagen mit Online Learning
"""
import joblib
import numpy as np
from typing import Dict, Any, Optional, List
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import SGDClassifier
from sklearn.preprocessing import StandardScaler
from config import settings as config_settings
from ml.feature_engineering import extract_features
import json
import os


class PredictionModel:
    def __init__(self, model_path: str = None):
        self.model_path = model_path or config_settings.ML_MODEL_PATH
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = [
            'current_score_diff', 'time_elapsed', 'time_remaining',
            'shots_on_goal', 'assists', 'penalties',
            'bully_won', 'bully_lost',
            'powerplay_opportunities', 'boxplay_opportunities',
            'total_plus', 'total_minus', 'plus_minus_diff',
            'momentum', 'player_performance'
        ]
        self.predictions_history_path = Path(self.model_path).parent / "predictions_history.json"
        self.predictions_history = self._load_predictions_history()
        self._load_model()
        
        # ML-Modelle für erweiterte Vorhersagen
        self.next_event_model = None  # Für nächstes Event
        self.next_event_label_encoder = None  # LabelEncoder für Event-Modell
        self.next_event_player_model = None  # Für Spieler-Vorhersage bei Events
        self.next_event_player_encoder = None  # LabelEncoder für Spieler-IDs
        self.line_performance_model = None  # Für Linien-Performance
        self._load_event_models()
        
        # Tracking: Welche Spiele wurden bereits für Training verwendet
        self.trained_games_path = Path(self.model_path).parent / "trained_games.json"
        self.trained_game_ids = self._load_trained_games()
        
        # Genauigkeits-Tracking
        self.accuracy_history_path = Path(self.model_path).parent / "accuracy_history.json"
        self.accuracy_history = self._load_accuracy_history()
    
    def _load_model(self):
        """Lädt trainiertes Modell oder erstellt neues"""
        model_file = Path(self.model_path)
        if model_file.exists():
            try:
                data = joblib.load(self.model_path)
                self.model = data.get('model')
                self.scaler = data.get('scaler', StandardScaler())
            except Exception as e:
                print(f"Fehler beim Laden des Modells: {e}")
                self.model = None
        else:
            print(f"Modell nicht gefunden: {self.model_path}. Wird beim ersten Training erstellt.")
            self.model = None
    
    def _load_event_models(self):
        """Lädt ML-Modelle für erweiterte Vorhersagen"""
        event_model_path = Path(self.model_path).parent / "next_event_model.pkl"
        event_player_model_path = Path(self.model_path).parent / "next_event_player_model.pkl"
        line_model_path = Path(self.model_path).parent / "line_performance_model.pkl"
        
        if event_model_path.exists():
            try:
                data = joblib.load(event_model_path)
                self.next_event_model = data.get('model')
                self.next_event_label_encoder = data.get('label_encoder')
            except Exception as e:
                print(f"Fehler beim Laden des Event-Modells: {e}")
                self.next_event_model = None
                self.next_event_label_encoder = None
        
        if event_player_model_path.exists():
            try:
                data = joblib.load(event_player_model_path)
                self.next_event_player_model = data.get('model')
                self.next_event_player_encoder = data.get('label_encoder')
            except Exception as e:
                print(f"Fehler beim Laden des Event-Spieler-Modells: {e}")
                self.next_event_player_model = None
                self.next_event_player_encoder = None
        
        if line_model_path.exists():
            try:
                data = joblib.load(line_model_path)
                self.line_performance_model = data.get('model')
                if self.line_performance_model:
                    print(f"✅ Linien-Performance-Modell geladen von {line_model_path}")
            except Exception as e:
                print(f"Fehler beim Laden des Linien-Modells: {e}")
                self.line_performance_model = None
        else:
            print(f"ℹ️  Linien-Performance-Modell nicht gefunden: {line_model_path}")
    
    def _save_model(self):
        """Speichert Modell"""
        try:
            Path(self.model_path).parent.mkdir(parents=True, exist_ok=True)
            joblib.dump({
                'model': self.model,
                'scaler': self.scaler
            }, self.model_path)
        except Exception as e:
            print(f"Fehler beim Speichern des Modells: {e}")
    
    def _load_predictions_history(self) -> List[Dict]:
        """Lädt Vorhersage-Historie"""
        if self.predictions_history_path.exists():
            try:
                with open(self.predictions_history_path, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def _save_predictions_history(self):
        """Speichert Vorhersage-Historie"""
        try:
            with open(self.predictions_history_path, 'w') as f:
                json.dump(self.predictions_history, f, indent=2)
        except Exception as e:
            print(f"Fehler beim Speichern der Historie: {e}")
    
    def _load_trained_games(self) -> set:
        """Lädt Liste der bereits trainierten Spiel-IDs"""
        if self.trained_games_path.exists():
            try:
                with open(self.trained_games_path, 'r') as f:
                    data = json.load(f)
                    return set(data.get("game_ids", []))
            except:
                return set()
        return set()
    
    def _save_trained_games(self):
        """Speichert Liste der trainierten Spiel-IDs"""
        try:
            with open(self.trained_games_path, 'w') as f:
                json.dump({"game_ids": list(self.trained_game_ids)}, f, indent=2)
        except Exception as e:
            print(f"Fehler beim Speichern der trainierten Spiele: {e}")
    
    def _load_accuracy_history(self) -> List[Dict]:
        """Lädt Genauigkeits-Historie"""
        if self.accuracy_history_path.exists():
            try:
                with open(self.accuracy_history_path, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def _save_accuracy_history(self):
        """Speichert Genauigkeits-Historie"""
        try:
            with open(self.accuracy_history_path, 'w') as f:
                json.dump(self.accuracy_history, f, indent=2)
        except Exception as e:
            print(f"Fehler beim Speichern der Genauigkeits-Historie: {e}")
    
    def calculate_accuracy(self, api_client) -> Dict[str, float]:
        """Berechnet Genauigkeits-Metriken (Accuracy, Precision, Recall)"""
        if not self.predictions_history:
            return {"accuracy": 0.0, "precision": 0.0, "recall": 0.0, "f1": 0.0}
        
        # Hole alle beendeten Spiele
        all_games = api_client.get_games()
        finished_games = {g["id"]: g for g in all_games if g.get("status") == "finished"}
        
        true_positives = 0  # Vorhergesagt: Sieg, Tatsächlich: Sieg
        true_negatives = 0  # Vorhergesagt: Niederlage, Tatsächlich: Niederlage
        false_positives = 0  # Vorhergesagt: Sieg, Tatsächlich: Niederlage
        false_negatives = 0  # Vorhergesagt: Niederlage, Tatsächlich: Sieg
        
        for pred in self.predictions_history:
            game_id = pred.get("game_id")
            if game_id not in finished_games:
                continue
            
            # Berechne tatsächliches Ergebnis
            game = finished_games[game_id]
            events = api_client.get_game_events(game_id)
            game_players = game.get("players", []) or game.get("game_players", [])
            player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
            
            own_score = 0
            opponent_score = 0
            for event in events:
                if event.get("is_deleted", False):
                    continue
                if event.get("event_type") == "goal":
                    player_id = event.get("player_id")
                    if player_id and player_id in player_ids_set:
                        own_score += 1
                    else:
                        opponent_score += 1
            
            actual_win = 1 if own_score > opponent_score else 0
            predicted_win = 1 if pred.get("win_probability", 50) > 50 else 0
            
            if predicted_win == 1 and actual_win == 1:
                true_positives += 1
            elif predicted_win == 0 and actual_win == 0:
                true_negatives += 1
            elif predicted_win == 1 and actual_win == 0:
                false_positives += 1
            elif predicted_win == 0 and actual_win == 1:
                false_negatives += 1
        
        # Berechne Metriken
        total = true_positives + true_negatives + false_positives + false_negatives
        if total == 0:
            return {"accuracy": 0.0, "precision": 0.0, "recall": 0.0, "f1": 0.0}
        
        accuracy = (true_positives + true_negatives) / total
        precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0.0
        recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0.0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
        
        metrics = {
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "true_positives": true_positives,
            "true_negatives": true_negatives,
            "false_positives": false_positives,
            "false_negatives": false_negatives,
            "total": total
        }
        
        # Speichere in Historie
        self.accuracy_history.append({
            "timestamp": str(Path(__file__).stat().st_mtime),  # Vereinfacht
            "metrics": metrics
        })
        # Behalte nur letzte 100 Einträge
        if len(self.accuracy_history) > 100:
            self.accuracy_history = self.accuracy_history[-100:]
        self._save_accuracy_history()
        
        return metrics
    
    def _train_model(self, all_games: List[Dict], api_client) -> bool:
        """Trainiert Modell mit historischen Spielen"""
        if len(all_games) < 1:
            return False
        
        X = []
        y = []
        
        for game in all_games:
            if game.get("status") != "finished":
                continue
            
            try:
                # Hole Events und berechne Finalstand
                events = api_client.get_game_events(game["id"])
                
                # Hole Spiel-Details mit Spielern (falls nicht im game-Objekt)
                game_detail = api_client.get_game(game["id"])
                game_players = game_detail.get("players", []) or game.get("players", []) or game.get("game_players", [])
                
                # Extrahiere player_ids aus verschiedenen Formaten
                player_ids_set = set()
                for p in game_players:
                    # Format: {'player_id': 1, 'player_name': '...', ...}
                    player_id = p.get("player_id") or p.get("id")
                    if player_id:
                        player_ids_set.add(player_id)
                
                if not player_ids_set:
                    print(f"⚠️ WARNUNG: Spiel {game.get('id')} hat keine Spieler! Überspringe...")
                    print(f"   game_players: {game_players}")
                    continue
                
                own_score = 0
                opponent_score = 0
                for event in events:
                    if event.get("is_deleted", False):
                        continue
                    if event.get("event_type") == "goal":
                        player_id = event.get("player_id")
                        if player_id and player_id in player_ids_set:
                            own_score += 1
                        else:
                            opponent_score += 1
                
                # Extrahiere Features (mit finalem Stand)
                game_data = {
                    "current_time": 3600,  # Vollständiges Spiel
                    "status": "finished"
                }
                features = extract_features(game_data, events, player_ids_set)
                feature_vector = [features.get(name, 0) for name in self.feature_names]
                X.append(feature_vector)
                
                # Label: 1 = Sieg, 0 = Niederlage/Unentschieden
                label = 1 if own_score > opponent_score else 0
                y.append(label)
                # Debug: Zeige Training-Daten
                print(f"🔵 Training Spiel {game.get('id')}: {own_score}:{opponent_score} -> Label: {label} (1=Sieg, 0=Niederlage), Score-Diff: {features.get('current_score_diff', 0)}, player_ids_set={len(player_ids_set)} Spieler")
            except Exception as e:
                print(f"Fehler beim Verarbeiten von Spiel {game.get('id')}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        if len(X) < 1:
            return False
        
        X = np.array(X)
        y = np.array(y)
        
        # Debug: Zeige Training-Statistiken
        print(f"📊 Training-Statistiken: {len(X)} Spiele, {sum(y)} Siege, {len(y) - sum(y)} Niederlagen/Unentschieden")
        print(f"📊 Label-Verteilung: {sum(y)}x Label=1 (Sieg), {len(y) - sum(y)}x Label=0 (Niederlage)")
        
        # Skaliere Features
        if len(X) > 1:
            X_scaled = self.scaler.fit_transform(X)
        else:
            self.scaler.fit(X)
            X_scaled = self.scaler.transform(X)
        
        # Debug: Zeige Feature-Statistiken
        if len(X) > 0:
            print(f"📊 Feature-Statistiken (erste 3 Features):")
            print(f"   Score-Diff: min={X[:, 0].min():.1f}, max={X[:, 0].max():.1f}, mean={X[:, 0].mean():.1f}")
            if len(X[0]) > 1:
                print(f"   Time-Elapsed: min={X[:, 1].min():.1f}, max={X[:, 1].max():.1f}, mean={X[:, 1].mean():.1f}")
        
        # Trainiere Modell (Online Learning mit SGD)
        if self.model is None:
            self.model = SGDClassifier(loss='log_loss', learning_rate='adaptive', eta0=0.01, random_state=42)
        
        # Partielles Fit für Online Learning
        if hasattr(self.model, 'partial_fit'):
            classes = np.array([0, 1])
            self.model.partial_fit(X_scaled, y, classes=classes)
        else:
            # Fallback: Neu trainieren
            self.model = SGDClassifier(loss='log_loss', learning_rate='adaptive', eta0=0.01, random_state=42)
            self.model.fit(X_scaled, y)
        
        # Debug: Zeige Modell-Performance nach Training
        if len(X_scaled) > 0:
            train_predictions = self.model.predict(X_scaled)
            train_accuracy = (train_predictions == y).mean()
            print(f"📊 Training-Accuracy: {train_accuracy * 100:.1f}%")
        
        self._save_model()
        return True
    
    def _update_model_with_new_games(self, new_games: List[Dict], api_client):
        """Aktualisiert Modell mit neuen beendeten Spielen"""
        if not new_games:
            return
        
        X_new = []
        y_new = []
        
        for game in new_games:
            try:
                # Hole Events und berechne Finalstand
                events = api_client.get_game_events(game["id"])
                
                # Hole Spiel-Details mit Spielern (falls nicht im game-Objekt)
                game_detail = api_client.get_game(game["id"])
                game_players = game_detail.get("players", []) or game.get("players", []) or game.get("game_players", [])
                
                # Extrahiere player_ids aus verschiedenen Formaten
                player_ids_set = set()
                for p in game_players:
                    # Format: {'player_id': 1, 'player_name': '...', ...}
                    player_id = p.get("player_id") or p.get("id")
                    if player_id:
                        player_ids_set.add(player_id)
                
                if not player_ids_set:
                    print(f"⚠️ WARNUNG: Spiel {game.get('id')} hat keine Spieler! Überspringe...")
                    continue
                
                own_score = 0
                opponent_score = 0
                for event in events:
                    if event.get("is_deleted", False):
                        continue
                    if event.get("event_type") == "goal":
                        player_id = event.get("player_id")
                        if player_id and player_id in player_ids_set:
                            own_score += 1
                        else:
                            opponent_score += 1
                
                # Extrahiere Features (mit finalem Stand)
                game_data = {
                    "current_time": 3600,  # Vollständiges Spiel
                    "status": "finished"
                }
                features = extract_features(game_data, events, player_ids_set)
                feature_vector = [features.get(name, 0) for name in self.feature_names]
                X_new.append(feature_vector)
                
                # Label: 1 = Sieg, 0 = Niederlage/Unentschieden
                label = 1 if own_score > opponent_score else 0
                y_new.append(label)
                # Debug: Zeige Update-Daten
                print(f"🔄 Update Spiel {game.get('id')}: {own_score}:{opponent_score} -> Label: {label} (1=Sieg, 0=Niederlage), Score-Diff: {features.get('current_score_diff', 0)}")
            except Exception as e:
                print(f"Fehler beim Verarbeiten von Spiel {game.get('id')} für Update: {e}")
                continue
        
        if len(X_new) > 0:
            X_new = np.array(X_new)
            y_new = np.array(y_new)
            
            # Skaliere Features
            X_new = self.scaler.transform(X_new)
            
            # Online Learning mit partial_fit
            if self.model and hasattr(self.model, 'partial_fit'):
                classes = np.array([0, 1])
                self.model.partial_fit(X_new, y_new, classes=classes)
                self._save_model()
                print(f"✅ Hauptmodell aktualisiert mit {len(X_new)} neuen Spielen")
                print(f"📊 Update-Statistiken: {sum(y_new)} Siege, {len(y_new) - sum(y_new)} Niederlagen")
    
    def _update_model_from_predictions(self, api_client):
        """Aktualisiert Modell basierend auf Vorhersage-Historie und tatsächlichen Ergebnissen"""
        if not self.predictions_history:
            return
        
        # Hole alle beendeten Spiele
        all_games = api_client.get_games()
        finished_games = {g["id"]: g for g in all_games if g.get("status") == "finished"}
        
        # Finde Vorhersagen, die noch nicht verarbeitet wurden
        new_data = []
        for pred in self.predictions_history:
            game_id = pred.get("game_id")
            if game_id in finished_games and not pred.get("processed", False):
                # Berechne tatsächliches Ergebnis
                game = finished_games[game_id]
                events = api_client.get_game_events(game_id)
                game_players = game.get("players", []) or game.get("game_players", [])
                player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
                
                own_score = 0
                opponent_score = 0
                for event in events:
                    if event.get("is_deleted", False):
                        continue
                    if event.get("event_type") == "goal":
                        player_id = event.get("player_id")
                        if player_id and player_id in player_ids_set:
                            own_score += 1
                        else:
                            opponent_score += 1
                
                actual_result = 1 if own_score > opponent_score else 0
                
                # LERNE AUS ALLEN ERGEBNISSEN, nicht nur Fehlern
                # Das ist wichtig für kontinuierliches Online Learning
                features = pred.get("features", {})
                feature_vector = [features.get(name, 0) for name in self.feature_names]
                new_data.append((feature_vector, actual_result))
                
                pred["processed"] = True
        
        # Lerne aus neuen Daten
        if new_data:
            X_new = np.array([d[0] for d in new_data])
            y_new = np.array([d[1] for d in new_data])
            
            if len(X_new) > 0:
                X_new = self.scaler.transform(X_new)
                if self.model and hasattr(self.model, 'partial_fit'):
                    classes = np.array([0, 1])
                    self.model.partial_fit(X_new, y_new, classes=classes)
                    self._save_model()
        
        self._save_predictions_history()
    
    def update_after_event(self, game_id: int, api_client):
        """Aktualisiert Modell nach einem neuen Event (Live-Update)"""
        try:
            # Hole aktuelle Spiel-Daten
            game = api_client.get_game(game_id)
            if game.get("status") != "running":
                return  # Nur bei laufenden Spielen
            
            events = api_client.get_game_events(game_id)
            active_events = [e for e in events if not e.get("is_deleted", False)]
            
            if len(active_events) < 2:
                return  # Mindestens 2 Events für Update nötig
            
            # Berechne aktuelle Spielzeit
            current_time = max([e.get("game_time", 0) for e in active_events] + [0])
            game_data = {
                "current_time": current_time,
                "status": "running",
                "game_id": game_id
            }
            
            # Hole player_ids_set
            game_players = game.get("players", []) or game.get("game_players", [])
            player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
            
            # Extrahiere Features
            features = extract_features(game_data, active_events, player_ids_set)
            feature_vector = np.array([features.get(name, 0) for name in self.feature_names]).reshape(1, -1)
            
            # Skaliere Features
            if self.model and self.scaler:
                try:
                    feature_vector_scaled = self.scaler.transform(feature_vector)
                    
                    # Online Learning: Lerne aus dem aktuellen Spielzustand
                    # Verwende partial_fit mit einem temporären Label (wird später korrigiert)
                    # Für Live-Updates verwenden wir einen sehr kleinen Learning-Rate
                    if hasattr(self.model, 'partial_fit'):
                        # Verwende aktuellen Score-Diff als Proxy-Label
                        score_diff = features.get('current_score_diff', 0)
                        temp_label = 1 if score_diff > 0 else 0
                        
                        classes = np.array([0, 1])
                        # Sehr kleine Learning-Rate für Live-Updates
                        self.model.partial_fit(feature_vector_scaled, np.array([temp_label]), classes=classes)
                        print(f"🔄 Live-Update: Modell nach Event aktualisiert (Score-Diff: {score_diff})")
                except Exception as e:
                    print(f"Fehler bei Live-Update: {e}")
        except Exception as e:
            print(f"Fehler bei Live-Update nach Event: {e}")
    
    def predict(self, game_data: Dict, events: List[Dict], all_games: List[Dict] = None, game_id: int = None) -> Dict[str, Any]:
        """Macht Vorhersagen für ein Spiel mit Online Learning"""
        from services.api_client import api_client
        
        # Extrahiere Features - hole player_ids_set für korrekte Score-Diff Berechnung
        player_ids_set = None
        if game_id:
            try:
                game = api_client.get_game(game_id)
                game_players = game.get("players", []) or game.get("game_players", [])
                player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
                if not player_ids_set:
                    print(f"⚠️ WARNUNG: player_ids_set ist leer für Spiel {game_id}!")
            except Exception as e:
                print(f"⚠️ Fehler beim Laden von Spiel {game_id}: {e}")
                import traceback
                traceback.print_exc()
        else:
            print(f"⚠️ WARNUNG: game_id ist None, kann player_ids_set nicht laden!")
        
        features = extract_features(game_data, events, player_ids_set)
        
        # Debug: Zeige detaillierte Score-Berechnung
        own_goals = 0
        opponent_goals = 0
        for event in events:
            if event.get("is_deleted", False):
                continue
            if event.get("event_type") == "goal":
                player_id = event.get("player_id")
                if player_ids_set and player_id in player_ids_set:
                    own_goals += 1
                elif player_id is None or (player_ids_set and player_id not in player_ids_set):
                    opponent_goals += 1
        
        print(f"🔍 Features für Vorhersage: Score-Diff={features.get('current_score_diff', 0)}, Zeit={game_data.get('current_time', 0)}, Momentum={features.get('momentum', 0):.2f}")
        print(f"🔍 Score-Berechnung: Eigene Tore={own_goals}, Gegner Tore={opponent_goals}, player_ids_set={player_ids_set if player_ids_set else 'None'}")
        print(f"🔍 Events: {len(events)} total, {len([e for e in events if e.get('event_type') == 'goal' and not e.get('is_deleted', False)])} Tore")
        for event in events:
            if event.get("event_type") == "goal" and not event.get("is_deleted", False):
                player_id = event.get("player_id")
                print(f"   Tor: player_id={player_id}, in player_ids_set={player_id in player_ids_set if player_ids_set else 'N/A'}")
        
        # Trainiere/aktualisiere Modell wenn historische Daten verfügbar
        if all_games:
            finished_games = [g for g in all_games if g.get("status") == "finished"]
            print(f"📊 Spiele-Status: {len(all_games)} total, {len(finished_games)} beendet")
            for game in all_games:
                print(f"   Spiel {game.get('id')}: Status={game.get('status')}")
            
            if len(finished_games) >= 1:
                # Prüfe ob neue beendete Spiele vorhanden sind
                new_finished_games = [g for g in finished_games if g["id"] not in self.trained_game_ids]
                print(f"📊 Trainierte Spiel-IDs: {self.trained_game_ids}")
                print(f"📊 Neue beendete Spiele: {[g['id'] for g in new_finished_games]}")
                
                if self.model is None:
                    # Initiales Training
                    print(f"🚀 Starte initiales Training mit {len(finished_games)} beendeten Spielen...")
                    self._train_model(all_games, api_client)
                    # Markiere alle beendeten Spiele als trainiert
                    self.trained_game_ids.update([g["id"] for g in finished_games])
                    self._save_trained_games()
                    print(f"✅ Training abgeschlossen. Trainierte Spiel-IDs: {self.trained_game_ids}")
                elif new_finished_games:
                    # Neue Spiele vorhanden - aktualisiere Modell
                    print(f"🔄 {len(new_finished_games)} neue beendete Spiele gefunden. Aktualisiere Modelle...")
                    
                    # Aktualisiere Hauptmodell mit neuen Spielen
                    self._update_model_with_new_games(new_finished_games, api_client)
                    
                    # Markiere neue Spiele als trainiert
                    self.trained_game_ids.update([g["id"] for g in new_finished_games])
                    self._save_trained_games()
                else:
                    # Keine neuen Spiele, aber aktualisiere aus Vorhersage-Historie
                    self._update_model_from_predictions(api_client)
                
                # Trainiere/aktualisiere Event-Modell wenn genug Daten vorhanden
                if len(finished_games) >= 2:
                    # Prüfe ob Event-Modell neu trainiert werden muss
                    if not self.next_event_model:
                        # Initiales Training
                        self._train_next_event_model(all_games, api_client)
                    elif new_finished_games:
                        # Neue Spiele vorhanden - retrainiere Event-Modell mit allen Daten
                        print(f"🔄 Retrainiere Event-Modell mit {len(finished_games)} Spielen...")
                        self._train_next_event_model(all_games, api_client)
                
                # Trainiere/aktualisiere Linien-Performance-Modell
                if len(finished_games) >= 2:
                    if not self.line_performance_model:
                        # Initiales Training
                        print(f"🔄 Starte Training des Linien-Performance-Modells (2+ beendete Spiele vorhanden)...")
                        self._train_line_performance_model(all_games, api_client)
                        if self.line_performance_model:
                            print(f"✅ Linien-Performance-Modell erfolgreich trainiert!")
                        else:
                            print(f"⚠️  Linien-Performance-Modell konnte nicht trainiert werden (zu wenig Daten)")
                    elif new_finished_games:
                        # Neue Spiele vorhanden - retrainiere Linien-Modell
                        print(f"🔄 Retrainiere Linien-Performance-Modell mit {len(finished_games)} Spielen...")
                        self._train_line_performance_model(all_games, api_client)
        
        # Konvertiere zu Feature-Vektor
        feature_vector = np.array([features.get(name, 0) for name in self.feature_names]).reshape(1, -1)
        
        if self.model is None:
            # Dummy-Vorhersagen wenn kein Modell vorhanden
            return self._dummy_predictions(features, game_data, events, game_id)
        
        try:
            # Skaliere Features
            feature_vector_scaled = self.scaler.transform(feature_vector)
            
            # Vorhersage mit Modell
            if hasattr(self.model, 'predict_proba'):
                predictions = self.model.predict_proba(feature_vector_scaled)[0]
                # Debug: Zeige Wahrscheinlichkeiten und Features
                print(f"DEBUG Vorhersage: predict_proba = {predictions}, Klassen = {self.model.classes_ if hasattr(self.model, 'classes_') else 'N/A'}")
                print(f"DEBUG Features: Score-Diff={features.get('current_score_diff', 0)}, Zeit={game_data.get('current_time', 0)}, PlusMinus={features.get('plus_minus_diff', 0)}")
                # predictions[0] = Klasse 0 (Niederlage), predictions[1] = Klasse 1 (Sieg)
                win_probability = float(predictions[1] if len(predictions) > 1 else 0.5)
                print(f"DEBUG: win_probability = {win_probability * 100:.1f}%, lose_probability = {(1 - win_probability) * 100:.1f}%")
            else:
                # Fallback für Modelle ohne predict_proba
                prediction = self.model.predict(feature_vector_scaled)[0]
                win_probability = float(prediction)
                print(f"DEBUG: predict() = {prediction}, win_probability = {win_probability * 100:.1f}%")
            
            # Berechne erweiterte Vorhersagen
            next_event = self._predict_next_event(game_data, events, game_id, api_client)
            line_predictions = self._predict_line_performance(game_data, events, game_id, api_client)
            
            result = {
                'win_probability': win_probability * 100,
                'lose_probability': (1 - win_probability) * 100,
                'features': features,
                'next_event': next_event,
                'line_predictions': line_predictions
            }
            
            # Speichere Vorhersage für späteres Lernen
            # Verwende game_id Parameter (nicht aus game_data, da das den Parameter überschreiben würde)
            if game_id:
                self.predictions_history.append({
                    "game_id": game_id,
                    "win_probability": result['win_probability'],
                    "features": features,
                    "processed": False
                })
                self._save_predictions_history()
            
            return result
        except Exception as e:
            print(f"Fehler bei Vorhersage: {e}")
            return self._dummy_predictions(features, game_data, events, game_id)
    
    def _dummy_predictions(self, features: Dict, game_data: Dict = None, events: List[Dict] = None, game_id: int = None) -> Dict[str, Any]:
        """Dummy-Vorhersagen basierend auf Features"""
        from services.api_client import api_client
        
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
        
        # Berechne erweiterte Vorhersagen auch für Dummy
        next_event = {}
        line_predictions = {}
        if game_data and events is not None and game_id:
            try:
                next_event = self._predict_next_event(game_data, events, game_id, api_client)
                line_predictions = self._predict_line_performance(game_data, events, game_id, api_client)
            except:
                pass
        
        return {
            'win_probability': win_probability * 100,
            'lose_probability': (1 - win_probability) * 100,
            'features': features,
            'next_event': next_event,
            'line_predictions': line_predictions,
            'note': 'Dummy-Vorhersage (Modell nicht trainiert)'
        }
    
    def _train_next_event_model(self, all_games: List[Dict], api_client):
        """Trainiert ML-Modell für nächstes Event basierend auf historischen Spielen"""
        if len(all_games) < 2:
            return
        
        try:
            X = []
            y = []
            
            for game in all_games:
                if game.get("status") != "finished":
                    continue
                
                try:
                    game_events = api_client.get_game_events(game["id"])
                    active_events = sorted([e for e in game_events if not e.get("is_deleted", False)], 
                                         key=lambda x: (x.get("game_time", 0), x.get("timestamp", "")))
                    
                    if len(active_events) < 2:
                        continue
                    
                    # Hole Spiel-Details mit Spielern
                    game_detail = api_client.get_game(game["id"])
                    game_players = game_detail.get("players", []) or game.get("players", []) or game.get("game_players", [])
                    # Extrahiere player_ids aus verschiedenen Formaten
                    player_ids_set = set()
                    for p in game_players:
                        player_id = p.get("player_id") or p.get("id")
                        if player_id:
                            player_ids_set.add(player_id)
                    
                    # Für jedes Event: vorhersage basierend auf vorherigen Events
                    for i in range(1, len(active_events)):
                        prev_events = active_events[:i]
                        next_event = active_events[i]
                        
                        # Extrahiere Features
                        current_time = prev_events[-1].get("game_time", 0) if prev_events else 0
                        game_data_snapshot = {"current_time": current_time, "status": "running"}
                        features = extract_features(game_data_snapshot, prev_events, player_ids_set)
                        
                        # Bestimme Label
                        event_type = next_event.get("event_type")
                        player_id = next_event.get("player_id")
                        
                        if event_type == "goal":
                            if player_id in player_ids_set:
                                label = "goal_own"
                                # Speichere auch Spieler-ID für Training
                                player_label = player_id
                            else:
                                label = "goal_opponent"
                                player_label = None
                        elif event_type == "penalty" and player_id in player_ids_set:
                            label = "penalty_own"
                            player_label = player_id
                        else:
                            continue  # Überspringe andere Events
                        
                        # Feature-Vektor
                        feature_vector = [
                            features.get('current_score_diff', 0),
                            features.get('time_elapsed', 0),
                            features.get('momentum', 0),
                            features.get('plus_minus_diff', 0),
                            len([e for e in prev_events if e.get("event_type") == "goal" and e.get("player_id") in player_ids_set]),
                            len([e for e in prev_events if e.get("event_type") == "goal" and e.get("player_id") and e.get("player_id") not in player_ids_set])
                        ]
                        
                        X.append(feature_vector)
                        y.append(label)
                        
                        # Speichere auch Spieler-Label für Spieler-Modell (nur für goal_own und penalty_own)
                        if player_label is not None:
                            if not hasattr(self, '_player_training_data'):
                                self._player_training_data = {'X': [], 'y': []}
                            self._player_training_data['X'].append(feature_vector)
                            self._player_training_data['y'].append(player_label)
                except Exception as e:
                    print(f"Fehler beim Training für Spiel {game.get('id')}: {e}")
                    continue
            
            if len(X) < 10:  # Mindestens 10 Beispiele
                return
            
            from sklearn.ensemble import RandomForestClassifier
            from sklearn.preprocessing import LabelEncoder
            
            X = np.array(X)
            le = LabelEncoder()
            y_encoded = le.fit_transform(y)
            
            self.next_event_model = RandomForestClassifier(n_estimators=50, random_state=42)
            self.next_event_model.fit(X, y_encoded)
            self.next_event_label_encoder = le
            
            # Speichere Modell
            model_path = Path(self.model_path).parent / "next_event_model.pkl"
            joblib.dump({
                'model': self.next_event_model,
                'label_encoder': le
            }, model_path)
            
            print(f"Nächstes Event-Modell trainiert mit {len(X)} Beispielen")
            
            # Trainiere Spieler-Modell falls genug Daten vorhanden
            if hasattr(self, '_player_training_data') and len(self._player_training_data['X']) >= 10:
                try:
                    X_player = np.array(self._player_training_data['X'])
                    y_player = self._player_training_data['y']
                    
                    # Erstelle LabelEncoder für Spieler-IDs
                    from sklearn.preprocessing import LabelEncoder
                    le_player = LabelEncoder()
                    y_player_encoded = le_player.fit_transform(y_player)
                    
                    # Trainiere RandomForest für Spieler-Vorhersage
                    self.next_event_player_model = RandomForestClassifier(n_estimators=50, random_state=42)
                    self.next_event_player_model.fit(X_player, y_player_encoded)
                    self.next_event_player_encoder = le_player
                    
                    # Speichere Spieler-Modell
                    player_model_path = Path(self.model_path).parent / "next_event_player_model.pkl"
                    joblib.dump({
                        'model': self.next_event_player_model,
                        'label_encoder': le_player
                    }, player_model_path)
                    
                    print(f"Event-Spieler-Modell trainiert mit {len(X_player)} Beispielen")
                except Exception as e:
                    print(f"Fehler beim Training des Spieler-Modells: {e}")
            
            # Lösche temporäre Daten
            if hasattr(self, '_player_training_data'):
                delattr(self, '_player_training_data')
        except Exception as e:
            print(f"Fehler beim Training des Event-Modells: {e}")
            import traceback
            traceback.print_exc()
    
    def _predict_next_event(self, game_data: Dict, events: List[Dict], game_id: int, api_client) -> Dict[str, Any]:
        """Vorhersage für nächstes Event (Tor, Strafe, etc.)"""
        if not game_id:
            return {}
        
        try:
            # Hole Spiel-Daten
            game = api_client.get_game(game_id)
            game_players = game.get("players", []) or game.get("game_players", [])
            player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
            
            # Analysiere aktuelle Events für Vorhersage
            active_events = [e for e in events if not e.get("is_deleted", False)]
            
            # Extrahiere Features
            features = extract_features(game_data, active_events, player_ids_set)
            
            # Wenn ML-Modell trainiert ist, verwende es
            if self.next_event_model and hasattr(self, 'next_event_label_encoder'):
                try:
                    feature_vector = np.array([[
                        features.get('current_score_diff', 0),
                        features.get('time_elapsed', 0),
                        features.get('momentum', 0),
                        features.get('plus_minus_diff', 0),
                        len([e for e in active_events if e.get("event_type") == "goal" and e.get("player_id") in player_ids_set]),
                        len([e for e in active_events if e.get("event_type") == "goal" and e.get("player_id") and e.get("player_id") not in player_ids_set])
                    ]])
                    
                    prediction = self.next_event_model.predict(feature_vector)[0]
                    predicted_label = self.next_event_label_encoder.inverse_transform([prediction])[0]
                    
                    # Bestimme Spieler basierend auf ML-Vorhersage oder Heuristik
                    predicted_player_id = None
                    predicted_assist_id = None
                    
                    if predicted_label in ["goal_own", "penalty_own"]:
                        # Versuche ML-Spieler-Vorhersage
                        if self.next_event_player_model and hasattr(self, 'next_event_player_encoder'):
                            try:
                                player_prediction = self.next_event_player_model.predict(feature_vector)[0]
                                predicted_player_id = self.next_event_player_encoder.inverse_transform([player_prediction])[0]
                            except:
                                pass
                        
                        # Fallback: Heuristik basierend auf historischen Daten
                        if predicted_player_id is None:
                            player_goals = {}
                            player_assists = {}
                            player_plus_minus = {}
                            
                            for event in active_events:
                                pid = event.get("player_id")
                                if pid and pid in player_ids_set:
                                    if event.get("event_type") == "goal":
                                        player_goals[pid] = player_goals.get(pid, 0) + 1
                                    elif event.get("event_type") == "assist":
                                        player_assists[pid] = player_assists.get(pid, 0) + 1
                                    elif event.get("event_type") == "plus":
                                        player_plus_minus[pid] = player_plus_minus.get(pid, 0) + 1
                                    elif event.get("event_type") == "minus":
                                        player_plus_minus[pid] = player_plus_minus.get(pid, 0) - 1
                            
                            if predicted_label == "goal_own":
                                predicted_player_id = max(player_goals.items(), key=lambda x: x[1])[0] if player_goals else (max(player_plus_minus.items(), key=lambda x: x[1])[0] if player_plus_minus else (list(player_ids_set)[0] if player_ids_set else None))
                                predicted_assist_id = max(player_assists.items(), key=lambda x: x[1])[0] if player_assists else None
                            elif predicted_label == "penalty_own":
                                recent_penalties = [e for e in active_events if e.get("event_type") == "penalty" and e.get("player_id") in player_ids_set]
                                predicted_player_id = recent_penalties[-1].get("player_id") if recent_penalties else (list(player_ids_set)[0] if player_ids_set else None)
                    
                    # Erstelle Ergebnis
                    if predicted_label == "goal_own":
                        return {
                            "type": "goal_own",
                            "player_id": predicted_player_id,
                            "assist_player_id": predicted_assist_id
                        }
                    elif predicted_label == "goal_opponent":
                        return {"type": "goal_opponent"}
                    elif predicted_label == "penalty_own":
                        return {
                            "type": "penalty_own",
                            "player_id": predicted_player_id
                        }
                except Exception as e:
                    print(f"Fehler bei ML-Event-Vorhersage: {e}")
                    # Fallback auf Heuristik
            
            # Fallback: Heuristische Vorhersage
            own_goals = len([e for e in active_events if e.get("event_type") == "goal" and e.get("player_id") in player_ids_set])
            opponent_goals = len([e for e in active_events if e.get("event_type") == "goal" and e.get("player_id") and e.get("player_id") not in player_ids_set])
            
            player_goals = {}
            player_assists = {}
            player_plus_minus = {}
            
            for event in active_events:
                pid = event.get("player_id")
                if pid and pid in player_ids_set:
                    if event.get("event_type") == "goal":
                        player_goals[pid] = player_goals.get(pid, 0) + 1
                    elif event.get("event_type") == "assist":
                        player_assists[pid] = player_assists.get(pid, 0) + 1
                    elif event.get("event_type") == "plus":
                        player_plus_minus[pid] = player_plus_minus.get(pid, 0) + 1
                    elif event.get("event_type") == "minus":
                        player_plus_minus[pid] = player_plus_minus.get(pid, 0) - 1
            
            if own_goals > opponent_goals:
                return {"type": "goal_opponent"}
            elif own_goals < opponent_goals:
                best_scorer = max(player_goals.items(), key=lambda x: x[1])[0] if player_goals else (max(player_plus_minus.items(), key=lambda x: x[1])[0] if player_plus_minus else (list(player_ids_set)[0] if player_ids_set else None))
                best_assister = max(player_assists.items(), key=lambda x: x[1])[0] if player_assists else None
                return {
                    "type": "goal_own",
                    "player_id": best_scorer,
                    "assist_player_id": best_assister
                }
            else:
                recent_penalties = [e for e in active_events if e.get("event_type") == "penalty" and e.get("player_id") in player_ids_set]
                if recent_penalties:
                    return {
                        "type": "penalty_own",
                        "player_id": recent_penalties[-1].get("player_id")
                    }
                else:
                    best_scorer = max(player_goals.items(), key=lambda x: x[1])[0] if player_goals else (max(player_plus_minus.items(), key=lambda x: x[1])[0] if player_plus_minus else (list(player_ids_set)[0] if player_ids_set else None))
                    return {
                        "type": "goal_own",
                        "player_id": best_scorer,
                        "assist_player_id": None
                    }
        except Exception as e:
            print(f"Fehler bei Event-Vorhersage: {e}")
            import traceback
            traceback.print_exc()
            return {}
    
    def _train_line_performance_model(self, all_games: List[Dict], api_client):
        """Trainiert ML-Modell für Linien-Performance (Plus/Minus am Anfang)"""
        if len(all_games) < 2:
            return
        
        try:
            X = []
            y = []
            
            for game in all_games:
                if game.get("status") != "finished":
                    continue
                
                try:
                    game_events = api_client.get_game_events(game["id"])
                    active_events = sorted([e for e in game_events if not e.get("is_deleted", False)], 
                                         key=lambda x: (x.get("game_time", 0), x.get("timestamp", "")))
                    
                    if len(active_events) < 5:
                        continue  # Mindestens 5 Events für aussagekräftige Daten
                    
                    # Hole Spiel-Details mit Spielern
                    game_detail = api_client.get_game(game["id"])
                    game_players = game_detail.get("players", []) or game.get("players", []) or game.get("game_players", [])
                    
                    # Extrahiere player_ids aus verschiedenen Formaten
                    player_ids_set = set()
                    for p in game_players:
                        player_id = p.get("player_id") or p.get("id")
                        if player_id:
                            player_ids_set.add(player_id)
                    
                    if not player_ids_set:
                        print(f"⚠️ WARNUNG: Spiel {game.get('id')} hat keine Spieler für Linien-Training! Überspringe...")
                        continue
                    
                    # Erstelle Mapping: Spieler -> Linie und Linie -> Spieler
                    player_to_line = {}
                    line_to_players = {1: [], 2: [], 3: []}
                    for p in game_players:
                        pid = p.get("player_id") or p.get("id")
                        line_num = p.get("line_number")
                        if pid and line_num and line_num in [1, 2, 3]:
                            player_to_line[pid] = line_num
                            line_to_players[line_num].append(pid)
                    
                    # Berechne finales Plus/Minus pro Linie aus ALLEN Events des ganzen Spiels
                    # Verwende LINE_PLUS und LINE_MINUS Events (von Linien-Buttons)
                    line_plus_minus = {1: 0, 2: 0, 3: 0}
                    for event in active_events:
                        event_type = event.get("event_type")
                        line_num = event.get("line_number")  # Direkt aus Event (von Linien-Buttons)
                        
                        if line_num and line_num in [1, 2, 3]:
                            if event_type == "line_plus":
                                line_plus_minus[line_num] += 1
                            elif event_type == "line_minus":
                                line_plus_minus[line_num] -= 1
                    
                    # Extrahiere Features am Anfang des Spiels (current_time = 0)
                    # Diese Features werden verwendet, um am Anfang die Vorhersage zu machen
                    current_time = 0  # Am Anfang des Spiels
                    game_data_snapshot = {"current_time": current_time, "status": "running"}
                    # Verwende alle Events für Feature-Extraktion (für Momentum, etc.)
                    features = extract_features(game_data_snapshot, active_events, player_ids_set)
                    
                    # Feature-Vektor für jede Linie (am Anfang des Spiels)
                    for line_num in [1, 2, 3]:
                        # Hole Spieler-IDs für diese Linie
                        line_player_ids = line_to_players.get(line_num, [])
                        
                        # Berechne Spieler-Performance (Plus/Minus) aus vorherigen Spielen
                        player_perf = self._get_player_performance_history(line_player_ids, api_client, exclude_game_id=game["id"])
                        avg_player_plus_minus = player_perf.get("avg_plus_minus", 0.0)
                        player_games_played = player_perf.get("games_played", 0)
                        
                        # Berechne historische Linien-Performance (wie hat diese Linie in vorherigen Spielen abgeschnitten)
                        line_perf = self._get_line_performance_history(line_player_ids, line_num, api_client, exclude_game_id=game["id"])
                        avg_line_plus_minus = line_perf.get("avg_plus_minus", 0.0)
                        line_games_played = line_perf.get("games_played", 0)
                        
                        line_features = [
                            features.get('current_score_diff', 0),
                            current_time / 3600.0,  # time_elapsed (0.0 am Anfang)
                            1.0 - (current_time / 3600.0),  # time_remaining (1.0 am Anfang)
                            features.get('momentum', 0),
                            line_num,  # Linien-Nummer
                            avg_player_plus_minus,  # Durchschnittliches Plus/Minus der Spieler in dieser Linie
                            avg_line_plus_minus,  # Historische Linien-Performance
                            player_games_played / 10.0,  # Normalisierte Anzahl Spiele der Spieler (max 10)
                            line_games_played / 10.0  # Normalisierte Anzahl Spiele dieser Linie (max 10)
                        ]
                        
                        X.append(line_features)
                        # Label: Finales Plus/Minus für diese Linie (aus dem ganzen Spiel)
                        y.append(line_plus_minus[line_num])
                except Exception as e:
                    print(f"Fehler beim Training für Spiel {game.get('id')}: {e}")
                    import traceback
                    traceback.print_exc()
                    continue
            
            if len(X) < 10:  # Mindestens 10 Beispiele
                print(f"⚠️  Linien-Performance-Modell: Zu wenig Daten ({len(X)} Beispiele, benötigt: 10)")
                return
            
            print(f"🔄 Trainiere Linien-Performance-Modell mit {len(X)} Beispielen...")
            
            from sklearn.ensemble import RandomForestRegressor
            
            X = np.array(X)
            y = np.array(y)
            
            # Trainiere RandomForest Regressor für Plus/Minus Vorhersage
            self.line_performance_model = RandomForestRegressor(n_estimators=50, random_state=42)
            self.line_performance_model.fit(X, y)
            
            # Speichere Modell
            model_path = Path(self.model_path).parent / "line_performance_model.pkl"
            joblib.dump({
                'model': self.line_performance_model
            }, model_path)
            
            print(f"✅ Linien-Performance-Modell trainiert mit {len(X)} Beispielen")
            print(f"   Modell gespeichert in: {model_path}")
            if len(y) > 0:
                print(f"   Plus/Minus Werte: min={y.min():.1f}, max={y.max():.1f}, mean={y.mean():.1f}")
        except Exception as e:
            print(f"Fehler beim Training des Linien-Performance-Modells: {e}")
            import traceback
            traceback.print_exc()
    
    def _predict_line_performance(self, game_data: Dict, events: List[Dict], game_id: int, api_client) -> Dict[int, Dict[str, int]]:
        """Vorhersage für Linien-Performance mit ML-Modell basierend auf historischen Spielen"""
        if not game_id:
            return {}
        
        try:
            # Berechne current_time aus Events falls nicht vorhanden
            current_time = game_data.get("current_time", 0)
            if current_time == 0 and events:
                # Berechne aus Events
                active_events = [e for e in events if not e.get("is_deleted", False)]
                if active_events:
                    current_time = max([e.get("game_time", 0) for e in active_events] + [0])
            
            # Hole Spiel-Daten
            game = api_client.get_game(game_id)
            game_players = game.get("players", []) or game.get("game_players", [])
            player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
            
            # Erstelle Mapping: Spieler -> Linie
            player_to_line = {}
            for p in game_players:
                pid = p.get("id") or p.get("player_id")
                line_num = p.get("line_number")
                if pid and line_num and line_num in [1, 2, 3]:
                    player_to_line[pid] = line_num
            
            # Analysiere bisherige Events pro Linie
            active_events = [e for e in events if not e.get("is_deleted", False)]
            
            line_stats = {1: {"goals_for": 0, "goals_against": 0, "plus": 0, "minus": 0},
                         2: {"goals_for": 0, "goals_against": 0, "plus": 0, "minus": 0},
                         3: {"goals_for": 0, "goals_against": 0, "plus": 0, "minus": 0}}
            
            # Zähle bisherige Performance
            for event in active_events:
                player_id = event.get("player_id")
                line_num = player_to_line.get(player_id)
                event_type = event.get("event_type")
                
                if event_type == "goal":
                    if player_id in player_ids_set:
                        if line_num and line_num in [1, 2, 3]:
                            line_stats[line_num]["goals_for"] += 1
                    else:
                        for ln in [1, 2, 3]:
                            line_stats[ln]["goals_against"] += 1 / 3
                elif event_type == "plus" and line_num and line_num in [1, 2, 3]:
                    line_stats[line_num]["plus"] += 1
                elif event_type == "minus" and line_num and line_num in [1, 2, 3]:
                    line_stats[line_num]["minus"] += 1
            
            # Berechne Features für ML-Vorhersage
            time_elapsed = current_time / 3600.0 if current_time > 0 else 0.1  # Mindestens 0.1
            time_remaining = max(0.1, 1.0 - time_elapsed)
            
            # Extrahiere Features aus game_data
            features = extract_features(game_data, events, player_ids_set)
            
            # Erstelle Mapping: Linie -> Spieler
            line_to_players = {1: [], 2: [], 3: []}
            for p in game_players:
                pid = p.get("id") or p.get("player_id")
                line_num = p.get("line_number")
                if pid and line_num and line_num in [1, 2, 3]:
                    line_to_players[line_num].append(pid)
            
            predictions = {}
            for line_num in [1, 2, 3]:
                stats = line_stats[line_num]
                
                # Hole Spieler-IDs für diese Linie
                line_player_ids = line_to_players.get(line_num, [])
                
                # Berechne Spieler-Performance (Plus/Minus) aus vorherigen Spielen
                player_perf = self._get_player_performance_history(line_player_ids, api_client, exclude_game_id=game_id)
                avg_player_plus_minus = player_perf.get("avg_plus_minus", 0.0)
                player_games_played = player_perf.get("games_played", 0)
                
                # Berechne historische Linien-Performance (wie hat diese Linie in vorherigen Spielen abgeschnitten)
                line_perf = self._get_line_performance_history(line_player_ids, line_num, api_client, exclude_game_id=game_id)
                avg_line_plus_minus = line_perf.get("avg_plus_minus", 0.0)
                line_games_played = line_perf.get("games_played", 0)
                
                # Berechne aktuelles Plus/Minus ZUERST (wird später verwendet)
                # Verwende LINE_PLUS und LINE_MINUS Events (von Linien-Buttons)
                current_plus_minus = 0
                for event in active_events:
                    event_type = event.get("event_type")
                    event_line_num = event.get("line_number")
                    if event_line_num == line_num and event_line_num in [1, 2, 3]:
                        if event_type == "line_plus":
                            current_plus_minus += 1
                        elif event_type == "line_minus":
                            current_plus_minus -= 1
                
                # Wenn ML-Modell trainiert ist, verwende es für Plus/Minus-Vorhersage am Anfang
                predicted_plus_minus = 0
                if self.line_performance_model:
                    # Mache Vorhersage am Anfang des Spiels (wenn noch keine oder sehr wenige Events)
                    # Verwende ML-Vorhersage wenn current_time sehr klein ist (z.B. < 5 Minuten)
                    if current_time <= 300:  # Erste 5 Minuten
                        try:
                            # Erstelle Feature-Vektor mit Spieler- und Linien-Performance
                            line_features = np.array([[
                                features.get('current_score_diff', 0),
                                time_elapsed,
                                time_remaining,
                                features.get('momentum', 0),
                                line_num,  # Linien-Nummer
                                avg_player_plus_minus,  # Durchschnittliches Plus/Minus der Spieler
                                avg_line_plus_minus,  # Historische Linien-Performance
                                player_games_played / 10.0,  # Normalisierte Anzahl Spiele der Spieler
                                line_games_played / 10.0  # Normalisierte Anzahl Spiele dieser Linie
                            ]])
                            
                            predicted_plus_minus = self.line_performance_model.predict(line_features)[0]
                            print(f"DEBUG: Linie {line_num} Plus/Minus Vorhersage (ML am Anfang): {predicted_plus_minus:.1f} (aktuell: {current_plus_minus})")
                            print(f"   Spieler-Performance: {avg_player_plus_minus:.1f} ({player_games_played} Spiele)")
                            print(f"   Linien-Performance: {avg_line_plus_minus:.1f} ({line_games_played} Spiele)")
                        except Exception as e:
                            print(f"Fehler bei ML-Linien-Vorhersage: {e}")
                            import traceback
                            traceback.print_exc()
                    else:
                        # Nach 5 Minuten: verwende aktuelles Plus/Minus
                        predicted_plus_minus = 0  # Wird nicht verwendet
                else:
                    print(f"DEBUG: Linie {line_num} - Kein ML-Modell trainiert (braucht mindestens 2 beendete Spiele mit genug Events)")
                
                # Für Tore: verwende Rate-basierte Vorhersage
                if time_elapsed > 0.1:
                    goals_for_rate = stats["goals_for"] / time_elapsed
                    goals_against_rate = stats["goals_against"] / time_elapsed
                else:
                    # Am Spielanfang: basiere auf historischen Daten
                    goals_for_rate, goals_against_rate = self._get_historical_line_rates(line_num, api_client)
                
                predicted_goals_for = max(0, int(round(goals_for_rate * time_remaining)))
                predicted_goals_against = max(0, int(round(goals_against_rate * time_remaining)))
                
                # Finales Plus/Minus: aktuell + Vorhersage (am Anfang des Spiels)
                if current_time <= 300 and self.line_performance_model:
                    # Am Anfang: verwende ML-Vorhersage
                    final_plus_minus = int(round(predicted_plus_minus))
                else:
                    # Später: verwende aktuelles Plus/Minus
                    final_plus_minus = current_plus_minus
                
                predictions[line_num] = {
                    "goals_for": predicted_goals_for,
                    "goals_against": predicted_goals_against,
                    "plus_minus": final_plus_minus
                }
            
            return predictions
        except Exception as e:
            print(f"Fehler bei Linien-Vorhersage: {e}")
            import traceback
            traceback.print_exc()
            return {}
    
    def _get_player_performance_history(self, player_ids: List[int], api_client, exclude_game_id: int = None) -> Dict[str, float]:
        """
        Berechnet durchschnittliche Spieler-Performance (Plus/Minus) aus vorherigen Spielen
        
        Args:
            player_ids: Liste der Spieler-IDs in dieser Linie
            api_client: API-Client für Datenzugriff
            exclude_game_id: Spiel-ID, die ausgeschlossen werden soll (aktuelles Spiel)
        
        Returns:
            Dict mit 'avg_plus_minus' (durchschnittliches Plus/Minus) und 'games_played' (Anzahl Spiele)
        """
        try:
            all_games = api_client.get_games()
            finished_games = [g for g in all_games if g.get("status") == "finished" and g.get("id") != exclude_game_id]
            
            if not finished_games:
                return {"avg_plus_minus": 0.0, "games_played": 0}
            
            total_plus_minus = 0.0
            games_with_player = 0
            
            for game in finished_games:
                try:
                    game_events = api_client.get_game_events(game["id"])
                    active_events = [e for e in game_events if not e.get("is_deleted", False)]
                    
                    # Prüfe ob einer der Spieler in diesem Spiel war
                    game_detail = api_client.get_game(game["id"])
                    game_players = game_detail.get("players", []) or game.get("players", []) or game.get("game_players", [])
                    game_player_ids = {p.get("player_id") or p.get("id") for p in game_players if p.get("player_id") or p.get("id")}
                    
                    # Prüfe ob mindestens einer der Spieler in diesem Spiel war
                    if not any(pid in game_player_ids for pid in player_ids):
                        continue
                    
                    games_with_player += 1
                    
                    # Berechne Plus/Minus für diese Spieler in diesem Spiel
                    player_plus_minus = 0
                    for event in active_events:
                        event_player_id = event.get("player_id")
                        if event_player_id in player_ids:
                            event_type = event.get("event_type")
                            if event_type == "plus":
                                player_plus_minus += 1
                            elif event_type == "minus":
                                player_plus_minus -= 1
                    
                    total_plus_minus += player_plus_minus
                except Exception as e:
                    continue
            
            if games_with_player == 0:
                return {"avg_plus_minus": 0.0, "games_played": 0}
            
            return {
                "avg_plus_minus": total_plus_minus / games_with_player,
                "games_played": games_with_player
            }
        except Exception as e:
            print(f"Fehler bei Berechnung der Spieler-Performance: {e}")
            return {"avg_plus_minus": 0.0, "games_played": 0}
    
    def _get_line_performance_history(self, player_ids: List[int], line_num: int, api_client, exclude_game_id: int = None) -> Dict[str, float]:
        """
        Berechnet historische Linien-Performance (Plus/Minus) aus vorherigen Spielen
        Basierend auf LINE_PLUS und LINE_MINUS Events für diese Linie
        
        Args:
            player_ids: Liste der Spieler-IDs in dieser Linie (für Identifikation)
            line_num: Linien-Nummer (1, 2, 3)
            api_client: API-Client für Datenzugriff
            exclude_game_id: Spiel-ID, die ausgeschlossen werden soll (aktuelles Spiel)
        
        Returns:
            Dict mit 'avg_plus_minus' (durchschnittliches Plus/Minus) und 'games_played' (Anzahl Spiele)
        """
        try:
            all_games = api_client.get_games()
            finished_games = [g for g in all_games if g.get("status") == "finished" and g.get("id") != exclude_game_id]
            
            if not finished_games:
                return {"avg_plus_minus": 0.0, "games_played": 0}
            
            total_plus_minus = 0.0
            games_with_line = 0
            
            for game in finished_games:
                try:
                    game_events = api_client.get_game_events(game["id"])
                    active_events = [e for e in game_events if not e.get("is_deleted", False)]
                    
                    # Prüfe ob diese Linie in diesem Spiel existiert
                    game_detail = api_client.get_game(game["id"])
                    game_players = game_detail.get("players", []) or game.get("players", []) or game.get("game_players", [])
                    
                    # Prüfe ob mindestens einer der Spieler in dieser Linie in diesem Spiel war
                    game_player_ids = {p.get("player_id") or p.get("id") for p in game_players if p.get("player_id") or p.get("id")}
                    if not any(pid in game_player_ids for pid in player_ids):
                        continue
                    
                    # Prüfe ob diese Linien-Nummer in diesem Spiel existiert
                    line_exists = any(p.get("line_number") == line_num for p in game_players)
                    if not line_exists:
                        continue
                    
                    games_with_line += 1
                    
                    # Berechne Plus/Minus für diese Linie aus LINE_PLUS/LINE_MINUS Events
                    line_plus_minus = 0
                    for event in active_events:
                        event_type = event.get("event_type")
                        event_line_num = event.get("line_number")
                        if event_line_num == line_num:
                            if event_type == "line_plus":
                                line_plus_minus += 1
                            elif event_type == "line_minus":
                                line_plus_minus -= 1
                    
                    total_plus_minus += line_plus_minus
                except Exception as e:
                    continue
            
            if games_with_line == 0:
                return {"avg_plus_minus": 0.0, "games_played": 0}
            
            return {
                "avg_plus_minus": total_plus_minus / games_with_line,
                "games_played": games_with_line
            }
        except Exception as e:
            print(f"Fehler bei Berechnung der Linien-Performance: {e}")
            return {"avg_plus_minus": 0.0, "games_played": 0}
    
    def _get_historical_line_rates(self, line_num: int, api_client) -> tuple:
        """Berechnet historische Tore-Rate pro Linie aus vergangenen Spielen"""
        try:
            all_games = api_client.get_games()
            finished_games = [g for g in all_games if g.get("status") == "finished"]
            
            if not finished_games:
                return (0.05, 0.05)  # Default-Rate
            
            total_goals_for = 0
            total_goals_against = 0
            total_time = 0
            
            for game in finished_games:
                try:
                    events = api_client.get_game_events(game["id"])
                    # Hole Spiel-Details mit Spielern
                    game_detail = api_client.get_game(game["id"])
                    game_players = game_detail.get("players", []) or game.get("players", []) or game.get("game_players", [])
                    # Extrahiere player_ids aus verschiedenen Formaten
                    player_ids_set = set()
                    for p in game_players:
                        player_id = p.get("player_id") or p.get("id")
                        if player_id:
                            player_ids_set.add(player_id)
                    
                    player_to_line = {}
                    for p in game_players:
                        pid = p.get("id") or p.get("player_id")
                        line = p.get("line_number")
                        if pid and line:
                            player_to_line[pid] = line
                    
                    game_events = [e for e in events if not e.get("is_deleted", False)]
                    game_time = max([e.get("game_time", 0) for e in game_events] + [3600])  # Mindestens 1 Stunde
                    
                    for event in game_events:
                        if event.get("event_type") == "goal":
                            player_id = event.get("player_id")
                            if player_to_line.get(player_id) == line_num:
                                if player_id in player_ids_set:
                                    total_goals_for += 1
                                else:
                                    total_goals_against += 1
                    
                    total_time += game_time / 3600.0  # In Stunden
                except:
                    continue
            
            if total_time > 0:
                goals_for_rate = total_goals_for / total_time
                goals_against_rate = total_goals_against / total_time
            else:
                goals_for_rate = 0.05
                goals_against_rate = 0.05
            
            return (goals_for_rate, goals_against_rate)
        except:
            return (0.05, 0.05)  # Default-Rate


# Globale Instanz
prediction_model = PredictionModel()

