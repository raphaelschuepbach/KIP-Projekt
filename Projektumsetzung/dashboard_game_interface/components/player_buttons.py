"""
Spieler-Button-Komponenten
"""
import dash_bootstrap_components as dbc
from dash import html, dcc
from utils.event_types import LINE_COLORS, EVENT_TYPES
from utils.event_types import get_event_display_name, get_event_color


def create_player_button(player_id: int, player_name: str, line_number: int = None, role: str = "field_player", event_counts: dict = None, disabled: bool = False):
    """Erstellt einen Spieler-Button mit Event-Buttons"""
    line_label = f"L{line_number}" if line_number else "T"
    color = LINE_COLORS.get(line_number, "#6c757d")
    event_counts = event_counts or {}
    
    # Event-Buttons basierend auf Rolle
    allowed_events = []
    if role == "goalkeeper":
        # Torhüter: nur Assist, Plus, Minus, Strafe (keine Linien-Plus/Minus)
        allowed_events = ["assist", "plus", "minus", "penalty"]
    else:
        # Feldspieler: alle Events außer Linien-Plus/Minus (werden separat angezeigt)
        allowed_events = [e for e in EVENT_TYPES if e not in ["line_plus", "line_minus"]]
    
    # Event-Buttons erstellen
    event_buttons = []
    for event_type in allowed_events:
        event_display = get_event_display_name(event_type)
        event_color = get_event_color(event_type)
        count = event_counts.get(event_type, 0)
        
        # Button-Text ohne Zählung (Zählung wird oberhalb angezeigt)
        button_text = f"{event_display}"
        
        event_buttons.append(
            html.Div([
                html.Small(f"{count}", className="d-block text-center mb-1", 
                          style={"fontSize": "0.9rem", "fontWeight": "bold", "color": event_color}),
                dbc.Button(
                    button_text,
                    id={"type": "player-event-button", "player_id": player_id, "event_type": event_type},
                    color="outline-primary",
                    size="sm",
                    className="w-100",
                    disabled=disabled,
                    style={"borderColor": event_color, "color": event_color, "opacity": "0.5" if disabled else "1.0"}
                )
            ], className="me-1 mb-2", style={"minWidth": "80px"})
        )
    
    return dbc.Card([
        dbc.CardBody([
            html.Div([
                html.Strong(player_name, className="d-block mb-2"),
                html.Small(f"Linie: {line_label}", className="text-muted mb-2 d-block")
            ]),
            html.Hr(className="my-2"),
            html.Div([
                html.Small("Events:", className="text-muted mb-1 d-block"),
                html.Div(event_buttons, className="d-flex flex-wrap")
            ])
        ])
    ], className="mb-3", style={"borderLeft": f"4px solid {color}"})


def create_players_by_line(players: list, is_finished: bool = False):
    """Erstellt Spieler-Gruppen nach Linien sortiert"""
    # Sortiere Spieler nach Linien
    players_by_line = {}
    
    for player in players:
        player_id = player.get("id") or player.get("player_id")
        player_name = player.get("name") or player.get("player_name")
        line_number = player.get("line_number")
        role = player.get("role", "field_player")
        
        # Prüfe ob player_id vorhanden ist
        if player_id is None:
            print(f"WARNUNG: Player ohne ID gefunden: {player}")
            continue
        
        # Stelle sicher, dass player_id ein Integer ist
        try:
            player_id = int(player_id)
        except (ValueError, TypeError):
            print(f"WARNUNG: Ungültige player_id: {player_id}")
            continue
        
        # Prüfe ob player_name vorhanden ist
        if not player_name:
            print(f"WARNUNG: Player ohne Name gefunden: {player}")
            continue
        
        # Bestimme Linie für Gruppierung
        # Spieler mit "Spielt nicht" (line_number = -999) werden nicht angezeigt
        NOT_SELECTED = -999
        if line_number == NOT_SELECTED or line_number is None:
            continue  # Überspringe Spieler mit "Spielt nicht"
        elif line_number == -1:
            line_key = "Torhüter"
        elif line_number == -2:
            line_key = "Torhüter-Ersatz"
        elif line_number == 0:
            line_key = "Ersatzspieler"
        else:
            line_key = f"Linie {line_number}"
        
        if line_key not in players_by_line:
            players_by_line[line_key] = []
        
        players_by_line[line_key].append({
            "id": player_id,
            "name": player_name,
            "line_number": line_number,
            "role": role
        })
    
    # Erstelle Cards für jede Linie
    line_cards = []
    # Sortiere Linien: Torhüter oben, dann Linie 1-3, dann Ersatzspieler, dann Ersatztorhüter unten
    # Spieler mit "Spielt nicht" (line_number = -999 oder None) werden nicht angezeigt
    line_order = ["Torhüter", "Linie 1", "Linie 2", "Linie 3", "Ersatzspieler", "Torhüter-Ersatz"]
    
    for line_key in line_order:
        if line_key in players_by_line:
            players_in_line = players_by_line[line_key]
            player_cards = []
            
            for player in players_in_line:
                player_card = create_player_button(
                    player_id=player["id"],
                    player_name=player["name"],
                    line_number=player["line_number"],
                    role=player["role"],
                    event_counts=player.get("event_counts", {}),
                    disabled=is_finished
                )
                player_cards.append(dbc.Col([player_card], width=12, md=6, lg=4))
            
            line_cards.append(
                dbc.Card([
                    dbc.CardHeader(html.H5(line_key, className="mb-0")),
                    dbc.CardBody([
                        dbc.Row(player_cards)
                    ])
                ], className="mb-4")
            )
    
    # Füge auch andere Linien hinzu, die nicht in der Standard-Reihenfolge sind
    for line_key, players_in_line in players_by_line.items():
        if line_key not in line_order:
            player_cards = []
            for player in players_in_line:
                player_card = create_player_button(
                    player_id=player["id"],
                    player_name=player["name"],
                    line_number=player["line_number"],
                    role=player["role"],
                    event_counts=player.get("event_counts", {}),
                    disabled=is_finished
                )
                player_cards.append(dbc.Col([player_card], width=12, md=6, lg=4))
            
            line_cards.append(
                dbc.Card([
                    dbc.CardHeader(html.H5(line_key, className="mb-0")),
                    dbc.CardBody([
                        dbc.Row(player_cards)
                    ])
                ], className="mb-4")
            )
    
    if not line_cards:
        return html.Div("Keine Spieler gefunden", className="text-muted")
    
    return html.Div(line_cards)
