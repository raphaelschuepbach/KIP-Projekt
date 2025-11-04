"""
Callbacks für Statistiken
"""
from dash import Input, Output, State, html, dcc
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from services.api_client import api_client


def register_statistics_callbacks(app):
    """Registriert Statistik-Callbacks"""
    
    @app.callback(
        Output("statistics-charts-container", "children"),
        [Input("statistics-game-select", "value"),
         Input("update-interval", "n_intervals")]
    )
    def update_statistics_charts(game_id, n_intervals):
        """Aktualisiert Statistik-Grafiken"""
        if not game_id:
            return html.Div("Kein Spiel ausgewählt")
        
        try:
            stats = api_client.get_statistics(game_id)
            
            # Spieler-Statistiken
            player_goals = stats.get("player_goals", {})
            player_assists = stats.get("player_assists", {})
            player_plus_minus = stats.get("player_plus_minus", {})
            
            # Hole Spieler-Namen (vereinfacht - sollte aus API kommen)
            charts = []
            
            # Tore-Diagramm
            if player_goals:
                fig_goals = go.Figure(data=[
                    go.Bar(x=list(player_goals.keys()), y=list(player_goals.values()), name="Tore")
                ])
                fig_goals.update_layout(title="Tore pro Spieler", xaxis_title="Spieler-ID", yaxis_title="Tore")
                charts.append(dbc.Col([
                    dcc.Graph(figure=fig_goals)
                ], width=6))
            
            # Assists-Diagramm
            if player_assists:
                fig_assists = go.Figure(data=[
                    go.Bar(x=list(player_assists.keys()), y=list(player_assists.values()), name="Assists")
                ])
                fig_assists.update_layout(title="Assists pro Spieler", xaxis_title="Spieler-ID", yaxis_title="Assists")
                charts.append(dbc.Col([
                    dcc.Graph(figure=fig_assists)
                ], width=6))
            
            if not charts:
                return html.Div("Noch keine Statistiken verfügbar")
            
            return dbc.Row(charts)
            
        except Exception as e:
            return html.Div(f"Fehler: {e}", className="text-danger")


def register_all_statistics_callbacks(app):
    from callbacks.statistics_callbacks import register_statistics_callbacks
    register_statistics_callbacks(app)

