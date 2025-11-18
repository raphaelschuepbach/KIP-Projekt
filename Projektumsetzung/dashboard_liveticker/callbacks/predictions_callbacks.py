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
        Output("predictions-container", "children", allow_duplicate=True),
        [Input("url", "pathname"),
         Input("liveticker-game-id-store", "data"),
         Input("update-interval", "n_intervals"),
         Input("websocket-message-trigger", "data")],
        prevent_initial_call=True
    )
    def update_predictions(pathname, game_id, n_intervals, ws_trigger):
        """Aktualisiert KI-Vorhersagen - nur auf Liveticker-Seite"""
        # Nur ausführen, wenn wir auf der Liveticker-Seite sind
        if pathname != "/liveticker":
            return html.Div()
        
        if not game_id:
            return html.Div()
        
        try:
            # Prüfe ob es bereits Spiele gibt (mindestens 3 für Vorhersagen)
            all_games = api_client.get_games()
            finished_games = [g for g in all_games if g.get("status") == "finished"]
            
            # Ab dem 3. Spiel Vorhersagen anzeigen
            if len(finished_games) < 2:
                return html.Div([
                    dbc.Alert("Vorhersagen werden ab dem dritten Spiel verfügbar sein.", 
                             color="info", className="mt-3")
                ])
            
            # Hole Spiel-Daten
            game = api_client.get_game(game_id)
            events = api_client.get_game_events(game_id)
            
            # Berechne aktuelle Spielzeit
            timer_data = game.get("timer_data", {})
            game_time = timer_data.get("seconds", 0) if timer_data else 0
            
            # Falls timer_data leer ist, berechne aus Events
            if game_time == 0 and events:
                active_events = [e for e in events if not e.get("is_deleted", False)]
                if active_events:
                    game_time = max([e.get("game_time", 0) for e in active_events] + [0])
            
            game_data = {
                "current_time": game_time,
                "status": game.get("status", "running"),
                "game_id": game_id
            }
            
            # Live-Update: Aktualisiere Modell nach Event (wenn WebSocket-Trigger)
            if ws_trigger and prediction_model:
                try:
                    prediction_model.update_after_event(game_id, api_client)
                except Exception as e:
                    print(f"Fehler bei Live-Update: {e}")
            
            # Mache Vorhersage (Modell lernt automatisch aus vorherigen Spielen)
            if prediction_model:
                predictions = prediction_model.predict(game_data, events, all_games, game_id)
            else:
                predictions = {}
            
            # Zeige Vorhersagen
            return create_predictions_display(predictions, game_id)
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return html.Div(f"Fehler: {e}", className="text-danger")


def create_predictions_display(predictions: Dict, game_id: int = None) -> html.Div:
    """Erstellt Vorhersage-Anzeige mit erweiterten Vorhersagen"""
    win_prob = predictions.get('win_probability', 0)
    lose_prob = predictions.get('lose_probability', 0)
    next_event = predictions.get('next_event', {})
    line_predictions = predictions.get('line_predictions', {})
    note = predictions.get('note', '')
    
    # Hole Spieler-Namen für Vorhersagen
    player_names = {}
    if game_id:
        try:
            game = api_client.get_game(game_id)
            game_players = game.get("players", []) or game.get("game_players", [])
            player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
            
            # Lade alle Spieler-Namen
            for player_id in player_ids_set:
                try:
                    # Konvertiere zu int falls nötig
                    pid_int = int(player_id) if isinstance(player_id, str) and player_id.isdigit() else player_id
                    player = api_client.get_player(pid_int)
                    player_name = player.get("name", f"Spieler {pid_int}")
                    # Speichere für verschiedene Key-Formate
                    player_names[player_id] = player_name
                    player_names[pid_int] = player_name
                    player_names[str(player_id)] = player_name
                    player_names[str(pid_int)] = player_name
                except Exception as e:
                    # Fallback
                    player_names[player_id] = f"Spieler {player_id}"
                    if isinstance(player_id, str) and player_id.isdigit():
                        player_names[int(player_id)] = f"Spieler {player_id}"
                    elif isinstance(player_id, int):
                        player_names[str(player_id)] = f"Spieler {player_id}"
            
            # Lade auch Spieler aus next_event falls vorhanden
            if next_event:
                for key in ['player_id', 'assist_player_id']:
                    player_id = next_event.get(key)
                    if player_id and player_id not in player_names:
                        try:
                            pid_int = int(player_id) if isinstance(player_id, str) and player_id.isdigit() else player_id
                            player = api_client.get_player(pid_int)
                            player_name = player.get("name", f"Spieler {pid_int}")
                            player_names[player_id] = player_name
                            player_names[pid_int] = player_name
                        except:
                            player_names[player_id] = f"Spieler {player_id}"
        except Exception as e:
            import traceback
            traceback.print_exc()
            pass
    
    # Nächstes Event anzeigen
    next_event_content = []
    if next_event:
        event_type = next_event.get('type', '')
        if event_type == 'goal_own':
            scorer_id = next_event.get('player_id')
            # Versuche verschiedene Key-Formate
            scorer_name = None
            if scorer_id:
                scorer_name = player_names.get(scorer_id)
                if not scorer_name:
                    scorer_name = player_names.get(int(scorer_id)) if isinstance(scorer_id, str) and scorer_id.isdigit() else None
                if not scorer_name:
                    scorer_name = player_names.get(str(scorer_id)) if isinstance(scorer_id, int) else None
                if not scorer_name:
                    scorer_name = f"Spieler {scorer_id}"
            else:
                scorer_name = "Unbekannt"
            
            assist_id = next_event.get('assist_player_id')
            assist_name = None
            if assist_id:
                assist_name = player_names.get(assist_id)
                if not assist_name:
                    assist_name = player_names.get(int(assist_id)) if isinstance(assist_id, str) and assist_id.isdigit() else None
                if not assist_name:
                    assist_name = player_names.get(str(assist_id)) if isinstance(assist_id, int) else None
                if not assist_name:
                    assist_name = f"Spieler {assist_id}"
            next_event_content = [
                html.H5("Nächstes Event: Tor für Wygorazzi", className="text-success mb-2"),
                html.P([html.Strong("Torschütze: "), scorer_name], className="mb-1"),
            ]
            if assist_name:
                next_event_content.append(html.P([html.Strong("Assist: "), assist_name], className="mb-0"))
        elif event_type == 'goal_opponent':
            next_event_content = [
                html.H5("Nächstes Event: Tor für Gegner", className="text-danger mb-2"),
            ]
        elif event_type == 'penalty_own':
            penalty_id = next_event.get('player_id')
            penalty_name = None
            if penalty_id:
                penalty_name = player_names.get(penalty_id)
                if not penalty_name:
                    penalty_name = player_names.get(int(penalty_id)) if isinstance(penalty_id, str) and penalty_id.isdigit() else None
                if not penalty_name:
                    penalty_name = player_names.get(str(penalty_id)) if isinstance(penalty_id, int) else None
                if not penalty_name:
                    penalty_name = f"Spieler {penalty_id}"
            else:
                penalty_name = "Unbekannt"
            next_event_content = [
                html.H5("Nächstes Event: Strafe für Wygorazzi", className="text-warning mb-2"),
                html.P([html.Strong("Spieler: "), penalty_name], className="mb-0"),
            ]
        else:
            next_event_content = [
                html.P("Keine Vorhersage für nächstes Event verfügbar", className="text-muted")
            ]
    else:
        next_event_content = [
            html.P("Keine Vorhersage für nächstes Event verfügbar", className="text-muted")
        ]
    
    # Linien-Vorhersagen (Plus/Minus am Anfang)
    line_content = []
    if line_predictions:
        for line_num in sorted([k for k in line_predictions.keys() if isinstance(k, int)]):
            line_pred = line_predictions[line_num]
            plus_minus = line_pred.get('plus_minus', 0)
            goals_for = line_pred.get('goals_for', 0)
            goals_against = line_pred.get('goals_against', 0)
            line_content.append(
                html.Div([
                    html.H6(f"Linie {line_num}", className="mb-2"),
                    html.P([html.Strong("Plus/Minus (Vorhersage): "), 
                           html.Span(f"{plus_minus:+d}", 
                                    style={"color": "green" if plus_minus > 0 else "red" if plus_minus < 0 else "gray",
                                           "fontSize": "1.2rem", "fontWeight": "bold"})],
                          className="mb-2"),
                    html.P([html.Strong("Vorhergesagte Tore: "), str(goals_for)], className="mb-1 text-muted"),
                    html.P([html.Strong("Vorhergesagte Gegentore: "), str(goals_against)], className="mb-0 text-muted")
                ], className="border p-3 mb-2")
            )
    else:
        line_content = [html.P("Keine Linien-Vorhersagen verfügbar", className="text-muted")]
    
    return dbc.Container([
        html.H3("KI-Vorhersagen", className="mb-4 mt-4"),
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
                    dbc.CardHeader("Nächstes Event"),
                    dbc.CardBody(next_event_content)
                ])
            ], width=12)
        ], className="mb-4"),
        
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Linien-Vorhersagen (Plus/Minus)"),
                    dbc.CardBody(line_content)
                ])
            ], width=12)
        ], className="mb-4"),
        
        html.Div([
            html.Small(note, className="text-muted")
        ]) if note else html.Div()
    ], fluid=True)

