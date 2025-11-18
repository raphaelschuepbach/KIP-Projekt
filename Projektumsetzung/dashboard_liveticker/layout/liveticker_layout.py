"""
Liveticker-Layout
"""
import dash_bootstrap_components as dbc
from dash import html, dcc


def liveticker_layout():
    """Layout für Liveticker - vertikale Timeline mit Timer und Spielstand"""
    # Die Komponenten live-game-status, timer-score-container, liveticker-timeline und predictions-container
    # sind im globalen Layout definiert, damit die Callbacks funktionieren
    # Sie werden durch den Callback toggle_liveticker_components angezeigt/versteckt
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H2("Liveticker", className="mb-4"),
                # Die Komponenten sind im globalen Layout und werden hier angezeigt
                # live-game-status, timer-score-container, liveticker-timeline werden oben angezeigt
                # predictions-container wird unten angezeigt
            ], width=12)
        ])
    ], fluid=True, className="p-4")
