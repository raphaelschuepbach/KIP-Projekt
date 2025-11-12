"""
Callbacks für Spielbericht
"""
from dash import Input, Output, State, callback_context, html
import dash_bootstrap_components as dbc
from typing import Dict, List
from services.api_client import api_client
from services.pdf_generator import pdf_generator
from ml.prediction_model import prediction_model
import base64


def register_report_callbacks(app):
    """Registriert Report-Callbacks"""
    
    @app.callback(
        [Output("report-game-select", "options"),
         Output("report-game-select", "value")],
        [Input("url", "pathname")]
    )
    def populate_report_game_selector(pathname):
        """Befüllt die Spiele-Auswahl - nur auf Bericht-Seite"""
        # Nur ausführen, wenn wir auf der Bericht-Seite sind
        if pathname != "/report":
            return [], None
        
        try:
            games = api_client.get_games()
            options = []
            for g in games:
                label = f"{g.get('opponent_name', 'Unbekannt')} ({g.get('status', 'unbekannt')})"
                options.append({"label": label, "value": g["id"]})
            default_value = options[0]["value"] if options else None
            return options, default_value
        except Exception:
            return [], None
    
    @app.callback(
        [Output("report-content", "children"),
         Output("pdf-download-button", "n_clicks"),
         Output("pdf-download-link", "href")],
        [Input("url", "pathname"),
         Input("report-game-select", "value"),
         Input("pdf-download-button", "n_clicks")],
        [State("pdf-download-link", "href")]
    )
    def update_report(pathname, game_id, download_clicks, current_href):
        """Aktualisiert Spielbericht - nur auf Bericht-Seite"""
        # Nur ausführen, wenn wir auf der Bericht-Seite sind
        if pathname != "/report":
            return html.Div(), 0, ""
        
        if not game_id:
            return html.Div("Kein Spiel ausgewählt"), 0, ""
        
        try:
            # Hole Spiel-Daten
            game = api_client.get_game(game_id)
            events = api_client.get_game_events(game_id)
            statistics = api_client.get_statistics(game_id)
            
            # KI-Vorhersagen
            game_data = {"current_time": 0, "status": game.get("status", "finished")}
            predictions = prediction_model.predict(game_data, events)
            
            # Generiere Report-Inhalt
            content = create_report_content(game, events, statistics, predictions)
            
            # PDF generieren bei Download-Click
            pdf_data = None
            download_href = ""
            if download_clicks and download_clicks > 0:
                pdf_bytes = pdf_generator.generate_game_report(game, events, statistics, predictions)
                pdf_base64 = base64.b64encode(pdf_bytes).decode()
                download_href = f"data:application/pdf;base64,{pdf_base64}"
            
            return content, download_clicks or 0, download_href
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return html.Div(f"Fehler: {e}", className="text-danger"), 0, ""


def create_report_content(game: Dict, events: List[Dict], statistics: Dict, predictions: Dict) -> html.Div:
    """Erstellt Report-Inhalt"""
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Spiel-Informationen"),
                    dbc.CardBody([
                        html.P([html.Strong("Gegner: "), game.get("opponent_name", "Unbekannt")]),
                        html.P([html.Strong("Datum: "), game.get("game_date", "Unbekannt")]),
                        html.P([html.Strong("Status: "), game.get("status", "Unbekannt")]),
                    ])
                ])
            ], width=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Zusammenfassung"),
                    dbc.CardBody([
                        html.P([html.Strong("Tore: "), str(sum(statistics.get("player_goals", {}).values()))]),
                        html.P([html.Strong("Assists: "), str(sum(statistics.get("player_assists", {}).values()))]),
                        html.P([html.Strong("Events: "), str(len([e for e in events if not e.get("is_deleted", False)]))]),
                    ])
                ])
            ], width=6)
        ], className="mb-4"),
        
        dbc.Row([
            dbc.Col([
                html.H4("Statistiken", className="mb-3"),
                html.Div(id="report-statistics")
            ], width=12)
        ]),
        
        html.Hr(),
        
        dbc.Row([
            dbc.Col([
                html.H4("KI-Vorhersagen", className="mb-3"),
                html.P([html.Strong("Siegwahrscheinlichkeit: "), f"{predictions.get('win_probability', 0):.1f}%"]),
                html.P([html.Strong("Konfidenz: "), f"{predictions.get('confidence', 0):.1f}%"]),
            ], width=12)
        ])
    ], fluid=True)

