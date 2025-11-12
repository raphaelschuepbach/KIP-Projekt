"""
Event-Typen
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


# Liste aller Event-Typen für Iteration
EVENT_TYPES = [e.value for e in EventType]


def get_event_display_name(event_type) -> str:
    """Gibt Display-Name für Event-Typ zurück"""
    # Unterstützt sowohl EventType-Enum als auch String
    if isinstance(event_type, str):
        try:
            event_type = EventType(event_type)
        except ValueError:
            return event_type  # Fallback: String selbst zurückgeben
    
    names = {
        EventType.GOAL: "Tor",
        EventType.ASSIST: "Assist",
        EventType.PLUS: "Plus",
        EventType.MINUS: "Minus",
        EventType.PENALTY: "Strafe",
        EventType.BULLY_WON: "Bully gewonnen",
        EventType.BULLY_LOST: "Bully verloren",
        EventType.POWERPLAY_PLUS: "Powerplay Plus",
        EventType.POWERPLAY_MINUS: "Powerplay Minus",
        EventType.BOXPLAY_PLUS: "Boxplay Plus",
        EventType.BOXPLAY_MINUS: "Boxplay Minus",
        EventType.LINE_PLUS: "Linie Plus",
        EventType.LINE_MINUS: "Linie Minus"
    }
    return names.get(event_type, event_type.value if hasattr(event_type, 'value') else str(event_type))


# Farbcodierung für Event-Typen
EVENT_COLORS = {
    EventType.GOAL: "#4CAF50",           # Grün
    EventType.ASSIST: "#2196F3",         # Blau
    EventType.PLUS: "#A5D6A7",           # Hellgrün
    EventType.MINUS: "#EF5350",          # Rot
    EventType.PENALTY: "#FF9800",        # Orange
    EventType.BULLY_WON: "#9C27B0",      # Lila
    EventType.BULLY_LOST: "#BA68C8",     # Helllila
    EventType.POWERPLAY_PLUS: "#FFEB3B", # Gelb
    EventType.POWERPLAY_MINUS: "#FFC107",# Amber
    EventType.BOXPLAY_PLUS: "#8BC34A",   # Hellgrün
    EventType.BOXPLAY_MINUS: "#CDDC39",  # Limette
    EventType.LINE_PLUS: "#00BCD4",      # Cyan
    EventType.LINE_MINUS: "#0097A7"      # Dunkelcyan
}


def get_event_color(event_type) -> str:
    """Gibt Farbe für Event-Typ zurück"""
    # Unterstützt sowohl EventType-Enum als auch String
    if isinstance(event_type, str):
        try:
            event_type = EventType(event_type)
        except ValueError:
            return "#607D8B"  # Standard-Grau
    
    return EVENT_COLORS.get(event_type, "#607D8B")  # Standard-Grau


# Farbcodierung für Linien
LINE_COLORS = {
    1: "#2196F3",  # Blau
    2: "#4CAF50",  # Grün
    3: "#FF9800",  # Orange
    None: "#9E9E9E"  # Grau (Torhüter)
}

