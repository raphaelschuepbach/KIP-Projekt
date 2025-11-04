"""
Spiel-Setup-Layout
"""
import dash_bootstrap_components as dbc
from dash import html, dcc
from utils.event_types import LINE_COLORS


def game_setup_layout():
    """Layout für Spiel-Setup"""
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H2("Neues Spiel erstellen", className="mb-4"),
                dbc.Input(
                    id="opponent-name-input",
                    type="text",
                    placeholder="Gegnername eingeben...",
                    className="mb-3"
                ),
                html.Div(id="player-selection-container"),
                dbc.Button(
                    "Spiel starten",
                    id="start-game-button",
                    color="primary",
                    size="lg",
                    className="mt-4 w-100",
                    disabled=True
                )
            ], width=12)
        ]),
        
        # Hidden stores
        dcc.Store(id="players-store", data=[]),
        dcc.Store(id="selected-players-store", data={}),
        dcc.Store(id="game-id-store", data=None),
    ], fluid=True, className="p-4")


def create_player_selection_card(player_id: int, player_name: str, role: str, is_selected: bool, selected_line: int = None):
    """Erstellt eine Spieler-Auswahl-Karte"""
    card_color = "light" if not is_selected else "primary"
    
    line_chips = []
    if is_selected:
        if role == "field_player":
            for line_num in [1, 2, 3]:
                chip_color = "primary" if selected_line == line_num else "secondary"
                line_chips.append(
                    dbc.Button(
                        f"L{line_num}",
                        id={"type": "line-chip", "index": f"{player_id}-{line_num}"},
                        color=chip_color,
                        className="me-2",
                        size="sm",
                        outline=True,
                        n_clicks=0
                    )
                )
        else:
            line_chips.append(
                html.Span("Torhüter", className="text-muted")
            )
    
    return dbc.Card([
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    dbc.Checkbox(
                        id={"type": "player-checkbox", "index": player_id},
                        value=is_selected,
                        className="me-2"
                    ),
                    html.Strong(player_name),
                ], width=6),
                dbc.Col([
                    html.Div(line_chips, id={"type": "line-chips-container", "index": player_id})
                ], width=6)
            ])
        ])
    ], className="mb-2", color=card_color, outline=not is_selected)

