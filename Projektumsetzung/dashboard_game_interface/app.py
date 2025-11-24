"""
Haupt-Dash-App für Spiel-Interface-Dashboard
"""
import dash
from dash import dcc, html
import dash_bootstrap_components as dbc
from layout import home_layout, game_setup_layout, game_play_layout, game_summary_layout

# Initialisiere Dash-App mit Bootstrap-Theme und Font Awesome
app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css"
    ],
    suppress_callback_exceptions=True
)

app.title = "Unihockey - Spiel-Interface"

# Haupt-Layout mit Navigation
app.layout = html.Div([
    dcc.Location(id="url", refresh=False),
    
    # Navigation
    dbc.NavbarSimple(
        children=[
            dbc.NavItem(dbc.NavLink("Spiel erstellen", href="/setup")),
            dbc.NavItem(dbc.NavLink("Spiel", href="/play")),
        ],
        brand="UHC Wygorazzi Wyssachen",
        brand_href="/",
        color="primary",
        dark=True,
        className="mb-4"
    ),
    
    # Page Content
    html.Div(id="page-content"),
    
    # Global Stores
    dcc.Store(id="game-state-store", data={"game_id": None, "players": []}),
    dcc.Store(id="global-timer-store", data={"seconds": 0, "is_running": False, "phase": "FIRST_HALF"}),
    # Stores für Game Setup (müssen global sein, damit sie nicht bei Layout-Wechsel verloren gehen)
    dcc.Store(id="players-store", data=[]),
    dcc.Store(id="selected-players-store", data={}),
    dcc.Store(id="game-id-store", data=None),
    dcc.Store(id="start-game-button-state-store", data={"disabled": True}),  # Store für Button-State
    dcc.Store(id="opponent-name-store", data=None),  # Store für Opponent-Name
    dcc.Store(id="game-date-store", data=None),  # Store für Game-Date
    # Stores für Button-Clicks (um Callback-Validierung zu umgehen)
    dcc.Store(id="start-game-play-button-clicks-store", data=0),
    dcc.Store(id="undo-button-clicks-store", data=0),
    dcc.Store(id="finish-game-button-clicks-store", data=0),
    dcc.Store(id="undo-button-disabled-store", data=True),  # Store für undo-button disabled Status
    dcc.Store(id="start-game-play-button-disabled-store", data=True),  # Store für start-game-play-button disabled Status
    dcc.Store(id="finish-game-button-disabled-store", data=True),  # Store für finish-game-button disabled Status
    # Timer-State-Store (muss global sein, damit Timer auch auf anderen Seiten läuft)
    dcc.Store(id="timer-state-store", data={"seconds": 0, "is_running": False}),
    # Events-Store (muss global sein, damit Callbacks nicht fehlschlagen)
    dcc.Store(id="events-store", data=[]),
    # Event-Trigger-Stores (müssen global sein, damit Callbacks nicht fehlschlagen)
    dcc.Store(id="event-created-trigger", data=0),
    dcc.Store(id="undo-trigger", data=0),
    dcc.Store(id="event-type-selected", data=None),
    # Timer-Interval (muss global sein, damit Timer auch auf anderen Seiten läuft)
    dcc.Interval(
        id="timer-interval",
        interval=1000,  # 1 Sekunde
        n_intervals=0,
        disabled=True
    ),
    # Update-Interval (muss global sein)
    dcc.Interval(
        id="update-interval",
        interval=2000,  # 2 Sekunden für Event-Updates
        n_intervals=0
    ),
    # Spiel-spezifische Komponenten (müssen global sein, damit Callbacks nicht fehlschlagen)
    # Diese werden nur angezeigt, wenn wir auf der /play Seite sind
    html.Div(id="offline-indicator", style={"display": "none"}),
    dcc.Dropdown(id="game-selection-dropdown", style={"display": "none"}),
    html.Div(id="score-display-container", style={"display": "none"}),
    html.Div(id="timer-container", style={"display": "none"}),
    html.Div(id="line-buttons-container", style={"display": "none"}),
    html.Div(id="player-buttons-container", style={"display": "none"}),
    html.Div(id="event-list-container", style={"display": "none"}),
    dbc.Button(id="start-game-play-button", style={"display": "none"}),
    dbc.Button(id="start-game-button", style={"display": "none"}),  # Für Setup-Seite
    dbc.Button(id="finish-game-button", style={"display": "none"}),
    dbc.Button(id="opponent-goal-button", style={"display": "none"}),
    dbc.Button(id="undo-button", style={"display": "none"}),
    # Input-Felder für Setup-Seite (müssen global sein, damit Callbacks nicht fehlschlagen)
    dbc.Input(id="opponent-name-input", style={"display": "none"}),
    dbc.Input(id="game-date-input", type="date", style={"display": "none"}),
    # Delete-Game-Komponenten (müssen global sein, damit Callbacks nicht fehlschlagen)
    dcc.Dropdown(id="delete-game-dropdown", style={"display": "none"}),
    dbc.Button(id="delete-game-button", style={"display": "none"}),
    dbc.Modal(id="event-dialog-modal", is_open=False, style={"display": "none"}),
    html.Div(id="event-dialog-body", style={"display": "none"}),
    dbc.Button(id="event-dialog-cancel", style={"display": "none"}),
    dbc.Button(id="event-dialog-confirm", style={"display": "none"}),
])

# Validation Layout: registriert alle Seiten, damit Callback-Inputs auf allen Routen bekannt sind
# WICHTIG: Alle Layouts müssen enthalten sein, damit Dash weiß, dass alle IDs existieren können
app.validation_layout = html.Div([
    # Haupt-Layout mit Navigation
    html.Div([
        dcc.Location(id="url", refresh=False),
        dbc.NavbarSimple(
            children=[
                dbc.NavItem(dbc.NavLink("Spiel erstellen", href="/setup")),
                dbc.NavItem(dbc.NavLink("Spiel", href="/play")),
            ],
            brand="UHC Wygorazzi Wyssachen",
            brand_href="/",
            color="primary",
            dark=True,
            className="mb-4"
        ),
        html.Div(id="page-content"),
        dcc.Store(id="game-state-store", data={"game_id": None, "players": []}),
        dcc.Store(id="global-timer-store", data={"seconds": 0, "is_running": False, "phase": "FIRST_HALF"}),
        dcc.Store(id="players-store", data=[]),
        dcc.Store(id="selected-players-store", data={}),
        dcc.Store(id="game-id-store", data=None),
        dcc.Store(id="start-game-button-state-store", data={"disabled": True}),  # Store für Button-State
        dcc.Store(id="opponent-name-store", data=None),  # Store für Opponent-Name
        dcc.Store(id="game-date-store", data=None),  # Store für Game-Date
        # Timer-State-Store (muss global sein, damit Timer auch auf anderen Seiten läuft)
        dcc.Store(id="timer-state-store", data={"seconds": 0, "is_running": False}),
        # Events-Store (muss global sein, damit Callbacks nicht fehlschlagen)
        dcc.Store(id="events-store", data=[]),
        # Event-Trigger-Stores (müssen global sein, damit Callbacks nicht fehlschlagen)
        dcc.Store(id="event-created-trigger", data=0),
        dcc.Store(id="undo-trigger", data=0),
        dcc.Store(id="event-type-selected", data=None),
        # Stores für Button-Clicks (um Callback-Validierung zu umgehen)
        dcc.Store(id="start-game-play-button-clicks-store", data=0),
        dcc.Store(id="undo-button-clicks-store", data=0),
        dcc.Store(id="finish-game-button-clicks-store", data=0),
        dcc.Store(id="undo-button-disabled-store", data=True),  # Store für undo-button disabled Status
        dcc.Store(id="start-game-play-button-disabled-store", data=True),  # Store für start-game-play-button disabled Status
        dcc.Store(id="finish-game-button-disabled-store", data=True),  # Store für finish-game-button disabled Status
        dcc.Store(id="finish-game-button-clicks-store", data=0),
        dcc.Store(id="undo-button-disabled-store", data=True),  # Store für undo-button disabled Status
        # Timer-Interval (muss global sein, damit Timer auch auf anderen Seiten läuft)
        dcc.Interval(
            id="timer-interval",
            interval=1000,  # 1 Sekunde
            n_intervals=0,
            disabled=True
        ),
        # Update-Interval (muss global sein)
        dcc.Interval(
            id="update-interval",
            interval=2000,  # 2 Sekunden für Event-Updates
            n_intervals=0
        ),
    ]),
    # Alle möglichen Seiten einmal rendern, damit deren Komponenten für die Callback-Validierung existieren
    home_layout(),
    game_setup_layout(),
    game_play_layout(),
    game_summary_layout(),
    # Stelle sicher, dass alle Output-Komponenten im validation_layout enthalten sind
    html.Div(id="offline-indicator"),
    dcc.Dropdown(id="game-selection-dropdown"),
    html.Div(id="score-display-container"),
    html.Div(id="timer-container"),
    html.Div(id="line-buttons-container"),
    html.Div(id="player-buttons-container"),
    html.Div(id="event-list-container"),
    dbc.Button(id="start-game-play-button"),
    dbc.Button(id="start-game-button"),  # Für Setup-Seite
    dbc.Button(id="finish-game-button"),
    dbc.Button(id="opponent-goal-button"),
    dbc.Button(id="undo-button"),
    # Input-Felder für Setup-Seite
    dbc.Input(id="opponent-name-input"),
    dbc.Input(id="game-date-input", type="date"),
    # Delete-Game-Komponenten
    dcc.Dropdown(id="delete-game-dropdown"),
    dbc.Button(id="delete-game-button"),
    dbc.Modal(id="event-dialog-modal", is_open=False),
    html.Div(id="event-dialog-body"),
    dbc.Button(id="event-dialog-cancel"),
    dbc.Button(id="event-dialog-confirm"),
])

# Callback für Navigation
@app.callback(
    dash.dependencies.Output("page-content", "children"),
    [dash.dependencies.Input("url", "pathname")]
)
def display_page(pathname):
    """Navigiert zwischen Seiten"""
    if pathname == "/setup":
        return game_setup_layout()
    elif pathname == "/play":
        return game_play_layout()
    elif pathname == "/summary":
        return game_summary_layout()
    else:  # "/" - Startseite
        return home_layout()


# Importiere und registriere Callbacks
from callbacks.game_callbacks import register_game_callbacks
from callbacks.timer_callbacks import register_timer_callbacks
from callbacks.event_callbacks import register_event_callbacks
from callbacks.player_callbacks import register_player_callbacks
from callbacks.navigation_callbacks import register_navigation_callbacks
from callbacks.offline_callbacks import register_offline_callbacks

# Registriere Callbacks
register_game_callbacks(app)
register_timer_callbacks(app)
register_event_callbacks(app)
register_player_callbacks(app)
register_navigation_callbacks(app)
register_offline_callbacks(app)


if __name__ == "__main__":
    app.run(debug=True, port=8501)

