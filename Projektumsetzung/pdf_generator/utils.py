from datetime import datetime
from typing import List, Dict, Any
import re

def format_time(seconds: int) -> str:
    """Formatiert Sekunden zu MM:SS"""
    minutes = seconds // 60
    remaining_seconds = seconds % 60
    return f"{minutes:02d}:{remaining_seconds:02d}"

def format_timestamp(timestamp: str) -> str:
    """Formatiert Timestamp zu lesbarem Format"""
    try:
        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        return dt.strftime("%H:%M:%S")
    except:
        return timestamp

def format_date(date_str: str) -> str:
    """Formatiert Datum zu deutschem Format"""
    try:
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime("%d.%m.%Y %H:%M")
    except:
        return date_str

def get_event_icon(event_type: str) -> str:
    """Gibt Icon für Event-Typ zurück"""
    icons = {
        'goal': '⚽',
        'assist': '🎯',
        'plus': '➕',
        'minus': '➖',
        'penalty': '⚠️',
        'bully_won': '✅',
        'bully_lost': '❌',
        'powerplay_plus': '⚡',
        'powerplay_minus': '⚡',
        'boxplay_plus': '🛡️',
        'boxplay_minus': '🛡️',
        'line_plus': '📈',
        'line_minus': '📉'
    }
    return icons.get(event_type, '📊')

def get_event_color(event_type: str) -> str:
    """Gibt Hex-Farbe für Event-Typ zurück"""
    colors = {
        'goal': '#4CAF50',
        'assist': '#2196F3',
        'plus': '#8BC34A',
        'minus': '#FF9800',
        'penalty': '#F44336',
        'bully_won': '#9C27B0',
        'bully_lost': '#607D8B',
        'powerplay_plus': '#00BCD4',
        'powerplay_minus': '#FF5722',
        'boxplay_plus': '#795548',
        'boxplay_minus': '#9E9E9E',
        'line_plus': '#3F51B5',
        'line_minus': '#E91E63'
    }
    return colors.get(event_type, '#757575')

def get_event_description(event_type: str) -> str:
    """Gibt deutsche Beschreibung für Event-Typ zurück"""
    descriptions = {
        'goal': 'Tor',
        'assist': 'Assist',
        'plus': 'Plus',
        'minus': 'Minus',
        'penalty': 'Strafe',
        'bully_won': 'Bully gewonnen',
        'bully_lost': 'Bully verloren',
        'powerplay_plus': 'Powerplay Plus',
        'powerplay_minus': 'Powerplay Minus',
        'boxplay_plus': 'Boxplay Plus',
        'boxplay_minus': 'Boxplay Minus',
        'line_plus': 'Linie Plus',
        'line_minus': 'Linie Minus'
    }
    return descriptions.get(event_type, event_type)

def calculate_game_duration(events: List[Dict[str, Any]]) -> str:
    """Berechnet die Spieldauer basierend auf Events"""
    if not events:
        return "00:00"
    
    max_time = max(event.get('game_time', 0) for event in events)
    return format_time(max_time)

def get_player_name(player_id: int, player_map: Dict[int, Dict[str, Any]]) -> str:
    """Gibt Spielername basierend auf ID zurück"""
    player = player_map.get(player_id)
    return player.get('name', f'Spieler {player_id}') if player else f'Spieler {player_id}'

def get_line_name(line_number: int) -> str:
    """Gibt Linienname zurück"""
    if line_number is None:
        return "Torhüter"
    return f"Linie {line_number}"

def group_events_by_period(events: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """Gruppiert Events nach Perioden"""
    periods = {
        '1. Drittel': [],
        '2. Drittel': [],
        '3. Drittel': []
    }
    
    for event in events:
        game_time = event.get('game_time', 0)
        if game_time < 600:  # 0-10 Minuten
            periods['1. Drittel'].append(event)
        elif game_time < 1200:  # 10-20 Minuten
            periods['2. Drittel'].append(event)
        else:  # 20+ Minuten
            periods['3. Drittel'].append(event)
    
    return periods

def calculate_period_stats(events: List[Dict[str, Any]]) -> Dict[str, int]:
    """Berechnet Statistiken für eine Periode"""
    stats = {
        'goals': 0,
        'assists': 0,
        'penalties': 0,
        'bully_won': 0,
        'bully_lost': 0,
        'total_events': len(events)
    }
    
    for event in events:
        event_type = event.get('event_type', '')
        if event_type == 'goal':
            stats['goals'] += 1
        elif event_type == 'assist':
            stats['assists'] += 1
        elif event_type == 'penalty':
            stats['penalties'] += 1
        elif event_type == 'bully_won':
            stats['bully_won'] += 1
        elif event_type == 'bully_lost':
            stats['bully_lost'] += 1
    
    return stats

def generate_summary_insights(game_data: Dict[str, Any]) -> List[str]:
    """Generiert Zusammenfassungs-Erkenntnisse"""
    insights = []
    
    try:
        events = game_data.get('events', [])
        if not events:
            return ["Keine Events für Analyse verfügbar"]
        
        # Event-Häufigkeit analysieren
        event_types = [event.get('event_type', '') for event in events]
        event_counts = {}
        for event_type in event_types:
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
        
        # Erkenntnisse generieren
        goals = event_counts.get('goal', 0)
        assists = event_counts.get('assist', 0)
        penalties = event_counts.get('penalty', 0)
        
        if goals > 3:
            insights.append(f"🔥 Hohe Torrate: {goals} Tore erzielt")
        
        if assists > 2:
            insights.append(f"🎯 Starke Teamarbeit: {assists} Assists")
        
        if penalties > 2:
            insights.append(f"⚠️ Disziplin verbessern: {penalties} Strafen")
        
        # Bully-Performance
        bully_won = event_counts.get('bully_won', 0)
        bully_lost = event_counts.get('bully_lost', 0)
        if bully_won + bully_lost > 0:
            bully_rate = (bully_won / (bully_won + bully_lost)) * 100
            insights.append(f"💪 Bully-Quote: {bully_rate:.1f}% ({bully_won}/{bully_won + bully_lost})")
        
        # Powerplay/Boxplay
        pp_plus = event_counts.get('powerplay_plus', 0)
        pp_minus = event_counts.get('powerplay_minus', 0)
        if pp_plus > 0:
            insights.append(f"⚡ Effektives Powerplay: {pp_plus} Plus-Events")
        
        bp_plus = event_counts.get('boxplay_plus', 0)
        bp_minus = event_counts.get('boxplay_minus', 0)
        if bp_plus > 0:
            insights.append(f"🛡️ Starke Boxplay-Defensive: {bp_plus} Plus-Events")
        
        # Zeit-basierte Erkenntnisse
        game_times = [event.get('game_time', 0) for event in events]
        if game_times:
            early_events = len([t for t in game_times if t < 300])  # Erste 5 Minuten
            if early_events > 2:
                insights.append(f"🚀 Starker Start: {early_events} Events in den ersten 5 Minuten")
            
            late_events = len([t for t in game_times if t > 1200])  # Nach 20 Minuten
            if late_events > 3:
                insights.append(f"💪 Starke Endphase: {late_events} Events nach 20 Minuten")
        
        # Spieler-Statistiken analysieren
        player_stats = game_data.get('statistics', {}).get('player_statistics', {})
        if player_stats:
            top_scorer = max(player_stats.items(), key=lambda x: x[1].get('goals', 0))
            if top_scorer[1].get('goals', 0) > 1:
                insights.append(f"⭐ Top-Scorer: Spieler {top_scorer[0]} mit {top_scorer[1].get('goals', 0)} Toren")
            
            # Plus/Minus Analyse
            positive_players = [pid for pid, stats in player_stats.items() if stats.get('plus_minus', 0) > 0]
            if len(positive_players) > len(player_stats) / 2:
                insights.append(f"📈 Mehrheit der Spieler mit positivem Plus/Minus ({len(positive_players)}/{len(player_stats)})")
    
    except Exception as e:
        insights.append(f"Fehler bei der Analyse: {e}")
    
    return insights if insights else ["Keine spezifischen Erkenntnisse verfügbar"]
