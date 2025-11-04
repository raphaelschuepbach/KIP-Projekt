"""
KI-Vorhersagen-Layout
"""
import dash_bootstrap_components as dbc
from dash import html, dcc


def predictions_layout():
    """Layout für KI-Vorhersagen"""
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H2("KI-Vorhersagen", className="mb-4"),
                
                # Spiel-Auswahl
                dbc.Select(
                    id="predictions-game-select",
                    options=[],
                    placeholder="Spiel auswählen...",
                    className="mb-3"
                ),
                
                # Vorhersagen-Anzeige
                html.Div(id="predictions-container")
            ], width=12)
        ])
    ], fluid=True, className="p-4")

