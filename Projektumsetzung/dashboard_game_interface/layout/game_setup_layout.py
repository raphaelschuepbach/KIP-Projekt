"""
Spiel-Setup-Layout
"""
import dash_bootstrap_components as dbc
from dash import html, dcc
from utils.event_types import LINE_COLORS


def game_setup_layout():
    """Layout für Spiel-Setup"""
    from datetime import datetime
    
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                dbc.Row([
                    dbc.Col([
                        html.H2("Neues Spiel erstellen", className="mb-4"),
                    ], width=8),
                    dbc.Col([
                        html.Div([
                            dbc.Label("Spiel löschen", className="mb-2"),
                            dcc.Dropdown(
                                id="delete-game-dropdown",
                                placeholder="Spiel auswählen...",
                                className="mb-2"
                            ),
                            dbc.Button(
                                "Spiel löschen",
                                id="delete-game-button",
                                color="danger",
                                size="sm",
                                className="w-100",
                                disabled=True
                            )
                        ], className="mt-2")
                    ], width=4)
                ]),
                
                # Gegnername
                dbc.Label("Gegnername", className="mb-2"),
                dbc.Input(
                    id="opponent-name-input",
                    type="text",
                    placeholder="Gegnername eingeben...",
                    className="mb-3"
                ),
                
                # Datum
                dbc.Label("Spieldatum", className="mb-2"),
                dbc.Input(
                    id="game-date-input",
                    type="date",
                    value=datetime.now().strftime("%Y-%m-%d"),
                    className="mb-4"
                ),
                
                # Spieler-Auswahl
                html.H4("Spieler auswählen", className="mb-3"),
                html.Div(
                    id="player-selection-container",
                    children=[html.Div("Lade Spieler...", className="text-muted")],
                    style={"minHeight": "200px", "width": "100%"}  # Mindesthöhe für bessere Sichtbarkeit
                ),
                
                dbc.Row([
                    dbc.Col([
                        dbc.Button(
                            "Spiel erstellen",
                            id="start-game-button",
                            color="primary",
                            size="lg",
                            className="mt-4 w-100",
                            disabled=True
                        )
                    ], width=12)
                ])
            ], width=12)
        ]),
        # Stores sind jetzt global in app.py definiert
    ], fluid=True, className="p-4")


def create_player_selection_card(player_id: int, player_name: str, role: str, selected_line: int = None):
    """Erstellt eine Spieler-Auswahl-Karte mit Dropdown für Linien-Auswahl
    
    Args:
        player_id: ID des Spielers
        player_name: Name des Spielers
        role: Rolle des Spielers ("field_player" oder "goalkeeper")
        selected_line: Zugewiesene Linie/Position
            - Feldspieler: 1, 2, 3 (Linien), 0 (Ersatzbank), None (nicht ausgewählt)
            - Torhüter: -1 (Torhüter), -2 (Torhüter-Ersatz), None (nicht ausgewählt)
    """
    # Rolle-Badge
    role_badge = dbc.Badge(
        "Feldspieler" if role == "field_player" else "Torhüter",
        color="info" if role == "field_player" else "warning",
        className="ms-2"
    )
    
    # Dropdown-Optionen basierend auf Rolle
    # Verwende einen speziellen Wert für "Nicht ausgewählt" statt None
    NOT_SELECTED = -999  # Spezieller Wert für "Nicht ausgewählt"
    
    if role == "field_player":
        options = [
            {"label": "Spielt nicht", "value": NOT_SELECTED},
            {"label": "Linie 1", "value": 1},
            {"label": "Linie 2", "value": 2},
            {"label": "Linie 3", "value": 3},
            {"label": "Ersatzspieler", "value": 0}
        ]
    else:  # goalkeeper
        options = [
            {"label": "Spielt nicht", "value": NOT_SELECTED},
            {"label": "Torhüter", "value": -1},
            {"label": "Ersatztorhüter", "value": -2}
        ]
    
    # Konvertiere selected_line: None -> NOT_SELECTED
    dropdown_value = selected_line if selected_line is not None else NOT_SELECTED
    
    # Visuelle Anzeige der ausgewählten Linie
    line_display = "Spielt nicht"
    if selected_line is not None and selected_line != NOT_SELECTED:
        if role == "field_player":
            if selected_line == 1:
                line_display = "Linie 1"
            elif selected_line == 2:
                line_display = "Linie 2"
            elif selected_line == 3:
                line_display = "Linie 3"
            elif selected_line == 0:
                line_display = "Ersatzspieler"
        else:  # goalkeeper
            if selected_line == -1:
                line_display = "Torhüter"
            elif selected_line == -2:
                line_display = "Ersatztorhüter"
    
    # Card-Farbe basierend auf Auswahl
    card_color = "success" if selected_line is not None and selected_line != -999 else "light"
    
    return dbc.Card([
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Strong(player_name),
                    role_badge,
                    html.Div([
                        html.Small(f"Ausgewählt: ", className="text-muted"),
                        html.Strong(line_display, className="text-success" if selected_line is not None and selected_line != NOT_SELECTED else "text-muted")
                    ], className="mt-2")
                ], width=4),
                dbc.Col([
                    dbc.Label("Linie auswählen:", className="mb-1", style={"fontSize": "0.9rem"}),
                    dcc.Dropdown(
                        id={"type": "player-line-dropdown", "index": player_id},
                        options=options,
                        value=dropdown_value,
                        placeholder="Linie auswählen...",
                        clearable=False,
                        className="mb-2"
                    )
                ], width=8)
            ])
        ])
    ], className="mb-2", color=card_color, outline=True)

