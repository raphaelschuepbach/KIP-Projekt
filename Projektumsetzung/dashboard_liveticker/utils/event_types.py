"""
Event-Typen für Liveticker-Dashboard
"""
from enum import Enum


class EventType(str, Enum):
    GOAL = "goal"
    ASSIST = "assist"
    PLUS = "plus"
    MINUS = "minus"
    PENALTY = "penalty"
    BULLY_WON = "bully_won"
    BULLY_LOST = "bully_lost"
    POWERPLAY_PLUS = "powerplay_plus"
    POWERPLAY_MINUS = "powerplay_minus"
    BOXPLAY_PLUS = "boxplay_plus"
    BOXPLAY_MINUS = "boxplay_minus"
    LINE_PLUS = "line_plus"
    LINE_MINUS = "line_minus"


def get_event_display_name(event_type: str) -> str:
    """Gibt Display-Name für Event-Typ zurück"""
    names = {
        "goal": "⚽ Tor",
        "assist": "🎯 Assist",
        "plus": "+ Plus",
        "minus": "- Minus",
        "penalty": "⚠️ Strafe",
        "bully_won": "🏆 Bully gewonnen",
        "bully_lost": "❌ Bully verloren",
        "powerplay_plus": "⚡ Powerplay Plus",
        "powerplay_minus": "⚡ Powerplay Minus",
        "boxplay_plus": "🛡️ Boxplay Plus",
        "boxplay_minus": "🛡️ Boxplay Minus",
        "line_plus": "📈 Linie Plus",
        "line_minus": "📉 Linie Minus"
    }
    return names.get(event_type, event_type)


def get_event_color(event_type: str) -> str:
    """Gibt Farbe für Event-Typ zurück"""
    colors = {
        "goal": "#4CAF50",  # Grün
        "assist": "#2196F3",  # Blau
        "plus": "#81C784",  # Hellgrün
        "minus": "#F44336",  # Rot
        "penalty": "#FF9800",  # Orange
        "bully_won": "#9C27B0",  # Lila
        "bully_lost": "#E91E63",  # Pink
        "powerplay_plus": "#FFEB3B",  # Gelb
        "powerplay_minus": "#FFC107",  # Orange-Gelb
        "boxplay_plus": "#FFEB3B",  # Gelb
        "boxplay_minus": "#FFC107",  # Orange-Gelb
        "line_plus": "#4CAF50",  # Grün
        "line_minus": "#F44336"  # Rot
    }
    return colors.get(event_type, "#757575")  # Standard: Grau

