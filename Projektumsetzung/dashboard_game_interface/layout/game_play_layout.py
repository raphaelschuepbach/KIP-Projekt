
"""
Spiel-Datenerfassung-Layout
"""
import dash_bootstrap_components as dbc
from dash import html, dcc


def game_play_layout():
    """Layout für Spiel-Datenerfassung"""
    # Die Komponenten offline-indicator, game-selection-dropdown, score-display-container,
    # timer-container, line-buttons-container und player-buttons-container sind jetzt
    # im globalen Layout und werden durch einen Callback angezeigt/versteckt
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.H2("Spiel-Datenerfassung", className="mb-4"),
                    # offline-indicator ist im globalen Layout
                    html.Div(id="offline-indicator", className="mb-2")
                ], className="d-flex justify-content-between align-items-center"),
                
                # Spiel-Auswahl Dropdown (ist im globalen Layout)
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
                
                # Score-Anzeige (ist im globalen Layout)
                html.Div(id="score-display-container", className="mb-4"),
                
                # Timer-Anzeige (ist im globalen Layout)
                html.Div(id="timer-container", className="mb-4"),
                
                # Spiel starten/beenden Buttons (sind im globalen Layout)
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
                
                # Gegner-Tor-Button und Rückgängig-Button (sind im globalen Layout)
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
                
                # Linien-Buttons (ist im globalen Layout)
                html.H4("Linien-Statistik", className="mb-3"),
                html.Div(id="line-buttons-container", className="mb-4"),
                
                html.Hr(),
                
                html.H4("Spieler", className="mb-3"),
                # player-buttons-container ist im globalen Layout
                html.Div(id="player-buttons-container"),
            ], width=12)
        ]),
        
        # Hidden stores (events-store, event-created-trigger, undo-trigger, event-type-selected, timer-state-store und timer-interval sind jetzt global in app.py)
        
        # Event-Dialog Modal (ist im globalen Layout)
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

