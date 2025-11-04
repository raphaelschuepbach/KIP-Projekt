"""
Spieler-Button-Komponenten
"""
import dash_bootstrap_components as dbc
from dash import html
from utils.event_types import LINE_COLORS


def create_player_button(player_id: int, player_name: str, line_number: int = None, role: str = "field_player"):
    """Erstellt einen Spieler-Button"""
    line_label = f"L{line_number}" if line_number else "T"
    color = LINE_COLORS.get(line_number)
    
    return dbc.Button(
        [
            html.Strong(player_name, className="d-block"),
            html.Small(line_label, className="text-muted")
        ],
        id={"type": "player-event-button", "index": player_id},
        color="primary",
        size="lg",
        className="m-2",
        style={"minWidth": "150px", "backgroundColor": color, "borderColor": color}
    )


def create_player_button_grid(players: list):
    """Erstellt Grid mit Spieler-Buttons"""
    buttons = []
    
    for player in players:
        player_id = player.get("id")
        player_name = player.get("name")
        line_number = player.get("line_number")
        role = player.get("role", "field_player")
        
        button = create_player_button(player_id, player_name, line_number, role)
        buttons.append(dbc.Col([button], width="auto"))
    
    return dbc.Row(buttons, className="justify-content-center")

