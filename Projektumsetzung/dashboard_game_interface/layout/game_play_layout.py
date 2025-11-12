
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
                
                # Spiel-Auswahl Dropdown
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Spiel auswählen", className="mb-2"),
                        dcc.Dropdown(
                            id="game-selection-dropdown",
                            placeholder="Spiel auswählen...",
                            className="mb-3"
                        )
                    ], width=12)
                ]),
                
                # Score-Anzeige (Wygorazzi - Tore - Gegner)
                html.Div(id="score-display-container", className="mb-4"),
                
                # Timer-Anzeige (nur wenn Spiel gestartet wurde)
                html.Div(id="timer-container", className="mb-4"),
                
                # Spiel starten/beenden Buttons
                dbc.Row([
                    dbc.Col([
                        dbc.Button(
                            "Spiel starten",
                            id="start-game-play-button",
                            color="success",
                            size="lg",
                            className="w-100 mb-2",
                            disabled=True
                        )
                    ], width=6),
                    dbc.Col([
                        dbc.Button(
                            "Spiel beenden",
                            id="finish-game-button",
                            color="warning",
                            size="lg",
                            className="w-100 mb-2",
                            disabled=True
                        )
                    ], width=6)
                ]),
                
                html.Hr(),
                
                # Gegner-Tor-Button und Rückgängig-Button
                dbc.Row([
                    dbc.Col([
                        dbc.Button(
                            "Gegner-Tor",
                            id="opponent-goal-button",
                            color="danger",
                            size="lg",
                            className="w-100 mb-3",
                            disabled=True
                        )
                    ], width=12, md=6),
                    dbc.Col([
                        dbc.Button(
                            "Rückgängig machen",
                            id="undo-button",
                            color="warning",
                            size="lg",
                            className="w-100 mb-3",
                            disabled=True
                        )
                    ], width=12, md=6)
                ]),
                
                html.Hr(),
                
                # Linien-Buttons (Plus/Minus für jede Linie)
                html.H4("Linien-Statistik", className="mb-3"),
                html.Div(id="line-buttons-container", className="mb-4"),
                
                html.Hr(),
                
                html.H4("Spieler", className="mb-3"),
                html.Div(id="player-buttons-container"),
            ], width=12)
        ]),
        
        # Hidden stores (timer-state-store und timer-interval sind jetzt global in app.py)
        dcc.Store(id="events-store", data=[]),
        dcc.Store(id="event-created-trigger", data=0),
        dcc.Store(id="undo-trigger", data=0),
        dcc.Store(id="event-type-selected", data=None),
        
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

