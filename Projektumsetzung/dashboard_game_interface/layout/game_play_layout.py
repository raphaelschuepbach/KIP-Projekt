"""
Spiel-Datenerfassung-Layout
"""
import dash_bootstrap_components as dbc
from dash import html, dcc


def game_play_layout():
    """Layout für Spiel-Datenerfassung"""
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.H2("Spiel-Datenerfassung", className="mb-4"),
                    html.Div(id="offline-indicator", className="mb-2")
                ], className="d-flex justify-content-between align-items-center"),
                html.Div(id="timer-container"),
                html.Hr(),
                html.H4("Spieler", className="mb-3"),
                html.Div(id="player-buttons-container"),
                html.Hr(),
                html.H4("Events", className="mb-3"),
                html.Div(id="event-list-container"),
                html.Hr(),
                dbc.ButtonGroup([
                    dbc.Button(
                        "Rückgängig",
                        id="undo-button",
                        color="danger",
                        className="me-2"
                    ),
                    dbc.Button(
                        "Spiel beenden",
                        id="finish-game-button",
                        color="warning"
                    )
                ], className="mt-3")
            ], width=12)
        ]),
        
        # Hidden stores
        dcc.Store(id="timer-state-store", data={"seconds": 0, "is_running": False}),
        dcc.Store(id="events-store", data=[]),
        dcc.Store(id="event-created-trigger", data=0),
        dcc.Store(id="undo-trigger", data=0),
        dcc.Store(id="event-type-selected", data=None),
        dcc.Interval(
            id="timer-interval",
            interval=1000,  # 1 Sekunde
            n_intervals=0,
            disabled=True
        ),
        dcc.Interval(
            id="update-interval",
            interval=2000,  # 2 Sekunden für Event-Updates
            n_intervals=0
        ),
        
        # Event-Dialog Modal
        dbc.Modal(
            [
                dbc.ModalHeader("Event auswählen"),
                dbc.ModalBody(id="event-dialog-body"),
                dbc.ModalFooter([
                    dbc.Button("Abbrechen", id="event-dialog-cancel", className="me-2"),
                    dbc.Button("Bestätigen", id="event-dialog-confirm", color="primary")
                ])
            ],
            id="event-dialog-modal",
            is_open=False
        )
    ], fluid=True, className="p-4")

