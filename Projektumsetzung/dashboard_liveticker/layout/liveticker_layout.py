"""
Liveticker-Layout
"""
import dash_bootstrap_components as dbc
from dash import html, dcc


def liveticker_layout():
    """Layout für Liveticker - vertikale Timeline mit Timer und Spielstand"""
    # Die Komponenten live-game-status, timer-score-container und liveticker-timeline
    # sind jetzt im globalen Layout und werden durch einen Callback angezeigt/versteckt
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H2("Liveticker", className="mb-4"),
                
                # Spiel-Status (wird durch Callback angezeigt/versteckt)
                html.Div(id="live-game-status-wrapper", className="mb-4"),
                
                # Timer und Spielstand (wird durch Callback angezeigt/versteckt)
                html.Div(id="timer-score-container-wrapper", className="mb-4"),
                
                # Event-Timeline (wird durch Callback angezeigt/versteckt)
                html.Div(id="liveticker-timeline-wrapper", style={
                    "position": "relative",
                    "minHeight": "600px",
                    "padding": "20px 0"
                })
            ], width=12)
        ])
    ], fluid=True, className="p-4")
