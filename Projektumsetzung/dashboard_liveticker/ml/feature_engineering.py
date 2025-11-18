"""
Feature-Engineering für KI-Vorhersagen
"""
from typing import Dict, List, Any
import pandas as pd
from datetime import datetime


def extract_features(game_data: Dict, events: List[Dict], player_ids_set: set = None) -> Dict[str, Any]:
    """Extrahiert Features für Vorhersage"""
    features = {}
    
    # Basis-Features
    features['current_score_diff'] = calculate_score_diff(events, player_ids_set)
    features['time_elapsed'] = game_data.get('current_time', 0) / 3000.0  # Normalisiert auf 0-1
    features['time_remaining'] = max(0, 1.0 - features['time_elapsed'])
    
    # Event-Features
    features['shots_on_goal'] = count_events(events, 'goal')
    features['assists'] = count_events(events, 'assist')
    features['penalties'] = count_events(events, 'penalty')
    features['bully_won'] = count_events(events, 'bully_won')
    features['bully_lost'] = count_events(events, 'bully_lost')
    
    # Powerplay/Boxplay
    features['powerplay_opportunities'] = count_events(events, 'powerplay_plus') + count_events(events, 'powerplay_minus')
    features['boxplay_opportunities'] = count_events(events, 'boxplay_plus') + count_events(events, 'boxplay_minus')
    
    # Plus/Minus
    features['total_plus'] = count_events(events, 'plus')
    features['total_minus'] = count_events(events, 'minus')
    features['plus_minus_diff'] = features['total_plus'] - features['total_minus']
    
    # Momentum (letzte 5 Minuten)
    current_time = game_data.get('current_time', 0)
    recent_events = [e for e in events if e.get('game_time', 0) >= max(0, current_time - 300)]
    features['momentum'] = calculate_momentum(recent_events)
    
    # Spieler-Performance
    features['player_performance'] = calculate_player_performance(events)
    
    return features


def calculate_score_diff(events: List[Dict], player_ids_set: set = None) -> int:
    """Berechnet aktuellen Spielstand-Unterschied (eigene Tore - Gegner Tore)"""
    own_goals = 0
    opponent_goals = 0
    
    for event in events:
        if event.get('is_deleted', False):
            continue
        if event.get('event_type') == 'goal':
            player_id = event.get('player_id')
            # Debug: Zeige Tor-Zuordnung
            if player_ids_set is None:
                print(f"⚠️ WARNUNG: player_ids_set ist None bei calculate_score_diff!")
            elif player_id is None:
                # player_id=None bedeutet Gegner-Tor
                opponent_goals += 1
            elif player_id in player_ids_set:
                # player_id in player_ids_set bedeutet eigenes Tor
                own_goals += 1
            else:
                # player_id nicht in player_ids_set bedeutet Gegner-Tor
                opponent_goals += 1
    
    return own_goals - opponent_goals


def count_events(events: List[Dict], event_type: str) -> int:
    """Zählt Events eines bestimmten Typs"""
    return len([e for e in events if e.get('event_type') == event_type and not e.get('is_deleted', False)])


def calculate_momentum(events: List[Dict]) -> float:
    """Berechnet Momentum (letzte N Minuten)"""
    if not events:
        return 0.0
    
    # Gewichte: Tore = 3, Assists = 1, Plus = 1, Minus = -1
    score = 0
    for event in events:
        event_type = event.get('event_type', '')
        if event_type == 'goal':
            score += 3
        elif event_type == 'assist':
            score += 1
        elif event_type == 'plus':
            score += 1
        elif event_type == 'minus':
            score -= 1
    
    return float(score) / max(len(events), 1)


def calculate_player_performance(events: List[Dict]) -> float:
    """Berechnet durchschnittliche Spieler-Performance"""
    if not events:
        return 0.0
    
    # Zähle Events pro Spieler
    player_events = {}
    for event in events:
        player_id = event.get('player_id')
        if player_id:
            if player_id not in player_events:
                player_events[player_id] = 0
            player_events[player_id] += 1
    
    if not player_events:
        return 0.0
    
    # Durchschnittliche Events pro Spieler
    avg_events = sum(player_events.values()) / len(player_events)
    return avg_events

