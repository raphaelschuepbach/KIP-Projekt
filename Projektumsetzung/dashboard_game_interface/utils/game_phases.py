"""
Spielphasen-Logik
"""
from enum import Enum


class GamePhase(str, Enum):
    FIRST_HALF = "FIRST_HALF"  # 0-20:00
    PAUSE = "PAUSE"  # 20:00-30:00
    SECOND_HALF = "SECOND_HALF"  # 30:00-50:00
    OVERTIME = "OVERTIME"  # > 50:00


def get_game_phase(seconds: int) -> GamePhase:
    """Gibt aktuelle Spielphase zurück"""
    if seconds < 1200:  # 0-20:00
        return GamePhase.FIRST_HALF
    elif seconds < 1800:  # 20:00-30:00
        return GamePhase.PAUSE
    elif seconds < 3000:  # 30:00-50:00
        return GamePhase.SECOND_HALF
    else:  # > 50:00
        return GamePhase.OVERTIME


def format_game_time(seconds: int) -> str:
    """Formatiert Spielzeit als MM:SS"""
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes:02d}:{secs:02d}"


def get_phase_display_name(phase: GamePhase) -> str:
    """Gibt Display-Name für Phase zurück"""
    names = {
        GamePhase.FIRST_HALF: "Erste Halbzeit",
        GamePhase.PAUSE: "PAUSE",
        GamePhase.SECOND_HALF: "Zweite Halbzeit",
        GamePhase.OVERTIME: "Verlängerung (Events = 40:00)"
    }
    return names.get(phase, phase.value)


def get_phase_color(phase: GamePhase) -> str:
    """Gibt Farbe für Phase zurück"""
    colors = {
        GamePhase.FIRST_HALF: "#E3F2FD",  # Blau
        GamePhase.PAUSE: "#FFF9C4",  # Gelb
        GamePhase.SECOND_HALF: "#E8F5E9",  # Grün
        GamePhase.OVERTIME: "#FFEBEE"  # Rot
    }
    return colors.get(phase, "#FFFFFF")

