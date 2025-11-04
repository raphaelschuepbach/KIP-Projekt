"""
Statistik-Layout
"""
import dash_bootstrap_components as dbc
from dash import html, dcc
import plotly.graph_objects as go


def statistics_layout():
    """Layout für Statistiken"""
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H2("Statistiken", className="mb-4"),
                
                # Spiel-Auswahl
                dbc.Select(
                    id="statistics-game-select",
                    options=[],
                    placeholder="Spiel auswählen...",
                    className="mb-3"
                ),
                
                # Grafiken
                html.Div(id="statistics-charts-container")
            ], width=12)
        ])
    ], fluid=True, className="p-4")

