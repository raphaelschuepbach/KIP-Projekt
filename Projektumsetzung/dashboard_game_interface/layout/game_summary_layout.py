"""
Spiel-Zusammenfassung-Layout
"""
import dash_bootstrap_components as dbc
from dash import html, dcc


def game_summary_layout():
    """Layout für Spiel-Zusammenfassung"""
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H2("Spiel-Zusammenfassung", className="mb-4"),
                html.Div(id="game-summary-content")
            ], width=12)
        ])
    ], fluid=True, className="p-4")

