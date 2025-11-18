"""
Haupt-Dash-App für Liveticker-Dashboard
"""
import dash
from dash import dcc, html
import dash_bootstrap_components as dbc
from layout import home_layout, liveticker_layout, statistics_layout, game_report_layout

# Initialisiere Dash-App mit Bootstrap-Theme und Font Awesome
app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css"
    ],
    suppress_callback_exceptions=True
)

app.title = "Unihockey - Liveticker"

# Haupt-Layout mit Navigation
app.layout = html.Div([
    dcc.Location(id="url", refresh=False),
    
    # Navigation
    dbc.NavbarSimple(
        children=[
            dbc.NavItem(dbc.NavLink("Liveticker", href="/liveticker")),
            dbc.NavItem(dbc.NavLink("Statistiken", href="/statistics")),
            dbc.NavItem(dbc.NavLink("Spielbericht", href="/report")),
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
    dcc.Store(id="game-state-store", data={"game_id": None}),
    dcc.Store(id="events-store", data=[]),
    dcc.Store(id="statistics-store", data={}),
    dcc.Store(id="websocket-state-store", data={"game_id": None, "is_connected": False}),
    dcc.Store(id="websocket-message-trigger", data=0),
    # Liveticker-spezifische Stores (müssen global sein, damit Callbacks nicht fehlschlagen)
    dcc.Store(id="liveticker-game-id-store", data=None),
    dcc.Store(id="liveticker-timer-store", data={"seconds": 0, "phase": "FIRST_HALF", "is_running": False}),
    dcc.Store(id="liveticker-score-store", data={"own": 0, "opponent": 0}),
    dcc.Store(id="liveticker-events-store", data=[]),
    
    # Interval für Updates
    dcc.Interval(
        id="update-interval",
        interval=2000,  # 2 Sekunden
        n_intervals=0
    ),
    # Liveticker Timer Interval (muss global sein, damit Callbacks nicht fehlschlagen)
    dcc.Interval(
        id="liveticker-timer-interval",
        interval=1000,  # 1 Sekunde
        n_intervals=0,
        disabled=True
    ),
    # Liveticker-spezifische Komponenten (müssen global sein, damit Callbacks nicht fehlschlagen)
    # Diese werden nur angezeigt, wenn wir auf der /liveticker Seite sind
    html.Div(id="live-game-status", style={"display": "none"}),
    html.Div(id="timer-score-container", style={"display": "none"}),
    html.Div(id="liveticker-timeline", style={"display": "none"}),
    html.Div(id="predictions-container", style={"display": "none"})
])

# Validation Layout: registriert alle Seiten, damit Callback-Inputs auf allen Routen bekannt sind
app.validation_layout = html.Div([
    app.layout,
    # Alle möglichen Seiten einmal rendern, damit deren Komponenten für die Callback-Validierung existieren
    home_layout(),
    liveticker_layout(),
    statistics_layout(),
    game_report_layout(),
    # Stelle sicher, dass alle Output-Komponenten im validation_layout enthalten sind
    html.Div(id="live-game-status"),
    html.Div(id="timer-score-container"),
    html.Div(id="liveticker-timeline"),
    html.Div(id="predictions-container"),
    dcc.Store(id="pdf-download-trigger", data=0),
])

# Callback für Navigation
@app.callback(
    dash.dependencies.Output("page-content", "children"),
    [dash.dependencies.Input("url", "pathname")]
)
def display_page(pathname):
    """Navigiert zwischen Seiten"""
    if pathname == "/statistics":
        return statistics_layout()
    elif pathname == "/report":
        return game_report_layout()
    elif pathname == "/liveticker":
        return liveticker_layout()
    else:  # "/" - Startseite
        return home_layout()


# Importiere und registriere Callbacks
from callbacks.liveticker_callbacks import register_all_liveticker_callbacks
from callbacks.statistics_callbacks import register_all_statistics_callbacks
from callbacks.websocket_callbacks import register_websocket_callbacks
from callbacks.predictions_callbacks import register_predictions_callbacks
from callbacks.report_callbacks import register_report_callbacks

# Registriere Callbacks
register_all_liveticker_callbacks(app)
register_all_statistics_callbacks(app)
register_websocket_callbacks(app)
register_predictions_callbacks(app)
register_report_callbacks(app)


if __name__ == "__main__":
    app.run(debug=True, port=8502)

