"""
Liveticker-Layout
"""
import dash_bootstrap_components as dbc
from dash import html, dcc


def liveticker_layout():
    """Layout für Liveticker"""
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H2("Liveticker", className="mb-4"),
                
                # Spiel-Auswahl
                dcc.Dropdown(
                    id="game-select-dropdown",
                    options=[],
                    placeholder="Spiel auswählen...",
                    className="mb-3"
                ),
                
                # Live-Game-Info
                html.Div(id="live-game-info", className="mb-4"),
                
                # Event-Timeline
                html.H4("Events", className="mb-3"),
                html.Div(id="liveticker-event-list", style={"maxHeight": "600px", "overflowY": "scroll"}),
                
                # Vorhersagen direkt unter dem Liveticker
                html.H4("KI-Vorhersagen", className="mt-4 mb-3"),
                html.Div(id="predictions-container"),

                # Interval für Updates (wird global in app.py definiert)
                
                # Hidden stores
                dcc.Store(id="liveticker-events-store", data=[]),
                dcc.Store(id="liveticker-game-id-store", data=None)
            ], width=12)
        ]),
    ], fluid=True, className="p-4")

