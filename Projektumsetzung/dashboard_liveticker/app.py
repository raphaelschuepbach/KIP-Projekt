"""
Haupt-Dash-App für Liveticker-Dashboard
"""
import dash
from dash import dcc, html
import dash_bootstrap_components as dbc
from layout import liveticker_layout, statistics_layout, game_report_layout

# Initialisiere Dash-App mit Bootstrap-Theme
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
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
            dbc.NavItem(dbc.NavLink("Bericht", href="/report")),
        ],
        brand="Unihockey Liveticker",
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
    
    # Interval für Updates
    dcc.Interval(
        id="update-interval",
        interval=2000,  # 2 Sekunden
        n_intervals=0
    )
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
    else:  # "/" oder "/liveticker"
        return liveticker_layout()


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

