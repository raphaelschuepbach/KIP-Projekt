"""
Callbacks für KI-Vorhersagen
"""
from dash import Input, Output, State, callback_context, html
import dash_bootstrap_components as dbc
from typing import Dict
from services.api_client import api_client
from ml.prediction_model import prediction_model


def register_predictions_callbacks(app):
    """Registriert Vorhersage-Callbacks"""
    
    @app.callback(
        Output("predictions-container", "children"),
        [Input("url", "pathname"),
         Input("game-select-dropdown", "value"),
         Input("update-interval", "n_intervals")],
        [State("events-store", "data")]
    )
    def update_predictions(pathname, game_id, n_intervals, events):
        """Aktualisiert KI-Vorhersagen - nur auf Liveticker-Seite"""
        # Nur ausführen, wenn wir auf der Liveticker-Seite sind
        if pathname != "/liveticker":
            return html.Div()
        
        if not game_id:
            return html.Div("Kein Spiel ausgewählt")
        
        try:
            # Hole Spiel-Daten
            game = api_client.get_game(game_id)
            
            # Berechne aktuelle Spielzeit (vereinfacht)
            # In Produktion: Timer-State vom Backend holen
            game_time = 0  # Placeholder
            
            game_data = {
                "current_time": game_time,
                "status": game.get("status", "running")
            }
            
            # Hole Events wenn nicht im State
            if not events:
                events = api_client.get_game_events(game_id)
            
            # Mache Vorhersage
            predictions = prediction_model.predict(game_data, events)
            
            # Zeige Vorhersagen
            return create_predictions_display(predictions)
            
        except Exception as e:
            return html.Div(f"Fehler: {e}", className="text-danger")


def create_predictions_display(predictions: Dict) -> html.Div:
    """Erstellt Vorhersage-Anzeige"""
    win_prob = predictions.get('win_probability', 0)
    lose_prob = predictions.get('lose_probability', 0)
    confidence = predictions.get('confidence', 0)
    note = predictions.get('note', '')
    
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Siegwahrscheinlichkeit"),
                    dbc.CardBody([
                        html.H2(f"{win_prob:.1f}%", className="text-success mb-3"),
                        dbc.Progress(
                            value=win_prob,
                            color="success",
                            className="mb-2"
                        ),
                        html.P("Wahrscheinlichkeit zu gewinnen", className="text-muted mb-0")
                    ])
                ])
            ], width=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Niederlagenwahrscheinlichkeit"),
                    dbc.CardBody([
                        html.H2(f"{lose_prob:.1f}%", className="text-danger mb-3"),
                        dbc.Progress(
                            value=lose_prob,
                            color="danger",
                            className="mb-2"
                        ),
                        html.P("Wahrscheinlichkeit zu verlieren", className="text-muted mb-0")
                    ])
                ])
            ], width=6)
        ], className="mb-4"),
        
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H5("Konfidenz", className="mb-2"),
                        html.H3(f"{confidence:.1f}%", className="mb-3"),
                        html.P("Wie sicher ist die Vorhersage?", className="text-muted mb-0")
                    ])
                ])
            ], width=12)
        ], className="mb-4"),
        
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Wichtige Faktoren"),
                    dbc.CardBody([
                        html.Ul([
                            html.Li(f"Tore: {predictions['features'].get('shots_on_goal', 0)}"),
                            html.Li(f"Momentum: {predictions['features'].get('momentum', 0):.1f}"),
                            html.Li(f"Plus/Minus: {predictions['features'].get('plus_minus_diff', 0)}"),
                        ])
                    ])
                ])
            ], width=12)
        ]),
        
        html.Div([
            html.Small(note, className="text-muted")
        ]) if note else html.Div()
    ], fluid=True)

