"""
Callbacks für Navigation und Game-State
"""
from dash import Input, Output, State, callback_context, html, dcc
from dash import no_update
from urllib.parse import parse_qs
import dash_bootstrap_components as dbc
from utils.event_types import get_event_display_name, get_event_color


def register_navigation_callbacks(app):
    """Registriert Navigation-Callbacks"""
    
    @app.callback(
        [Output("game-selection-dropdown", "options"),
         Output("game-selection-dropdown", "value")],
        [Input("url", "pathname")]
    )
    def load_games_dropdown(pathname):
        """Lädt alle Spiele für Dropdown"""
        if pathname != "/play":
            return [], None
        
        try:
            from services.api_client import api_client
            games = api_client.get_games()
            
            options = []
            for game in games:
                opponent = game.get("opponent_name", "Unbekannt")
                game_date = game.get("game_date", "")
                game_id = game.get("id")
                
                # Formatiere Datum
                if game_date:
                    try:
                        from datetime import datetime
                        date_obj = datetime.fromisoformat(game_date.replace("Z", "+00:00"))
                        date_str = date_obj.strftime("%d.%m.%Y")
                    except:
                        date_str = game_date[:10] if len(game_date) >= 10 else game_date
                else:
                    date_str = ""
                
                label = f"{opponent} - {date_str}" if date_str else opponent
                options.append({"label": label, "value": game_id})
            
            return options, None
        except Exception as e:
            print(f"Fehler beim Laden der Spiele: {e}")
            return [], None
    
    @app.callback(
        [Output("game-state-store", "data", allow_duplicate=True),
         Output("url", "search", allow_duplicate=True)],
        [Input("game-selection-dropdown", "value")],
        [State("url", "pathname")],
        prevent_initial_call=True
    )
    def update_game_from_dropdown(game_id, pathname):
        """Aktualisiert Game-State wenn Spiel im Dropdown ausgewählt wird"""
        if pathname != "/play" or not game_id:
            return no_update, no_update
        
        try:
            game_id_int = int(game_id)
            return {"game_id": game_id_int}, f"?game_id={game_id_int}"
        except:
            return no_update, no_update
    
    @app.callback(
        Output("game-state-store", "data"),
        [Input("url", "pathname"),
         Input("url", "search")]
    )
    def update_game_state(pathname, search):
        """Aktualisiert Game-State aus URL"""
        if pathname == "/play":
            # Parse game_id aus URL-Query
            if search:
                params = parse_qs(search[1:])  # Entferne '?' am Anfang
                game_id = params.get("game_id", [None])[0]
                if game_id:
                    try:
                        game_id = int(game_id)
                        return {"game_id": game_id}
                    except:
                        pass
        
        # Fallback: kein Game ausgewählt
        return {"game_id": None}
    
    
    @app.callback(
        Output("event-list-container", "children"),
        [Input("events-store", "data"),
         Input("update-interval", "n_intervals")]
    )
    def display_event_list(events, n_intervals):
        """Zeigt Event-Liste an"""
        if not events:
            return html.Div("Noch keine Events", className="text-muted")
        
        event_cards = []
        for event in reversed(events[-10:]):  # Zeige letzte 10 Events (neueste zuerst)
            if event.get("is_deleted", False):
                continue
            
            event_type = event.get("event_type", "")
            game_time = event.get("game_time", 0)
            player_id = event.get("player_id")
            line_number = event.get("line_number")
            
            # Format Zeit
            minutes = game_time // 60
            seconds = game_time % 60
            time_str = f"{minutes:02d}:{seconds:02d}"
            
            # Event-Display-Name
            display_name = get_event_display_name(event_type)
            event_color = get_event_color(event_type)
            
            card = dbc.Card([
                dbc.CardBody([
                    html.Div([
                        html.Strong(time_str, className="me-2"),
                        html.Span(display_name, className="me-2", style={"color": event_color}),
                        html.Small(f"L{line_number}" if line_number else "", className="text-muted")
                    ])
                ])
            ], className="mb-2", style={"borderLeft": f"4px solid {event_color}"})
            
            event_cards.append(card)
        
        if not event_cards:
            return html.Div("Noch keine Events", className="text-muted")
        
        # Sortiere Events chronologisch (neueste oben)
        return html.Div(event_cards)
    
    
    
    @app.callback(
        Output("opponent-goal-button", "disabled"),
        [Input("game-state-store", "data"),
         Input("timer-state-store", "data")],
        prevent_initial_call=False
    )
    def update_opponent_goal_button(game_state, timer_state):
        """Aktualisiert Gegner-Tor-Button State"""
        game_id = game_state.get("game_id") if game_state else None
        timer_state = timer_state or {"is_running": False}
        is_running = timer_state.get("is_running", False)
        
        # Button nur aktiv wenn Spiel ausgewählt und läuft
        return not (game_id and is_running)
    
    @app.callback(
        Output("event-created-trigger", "data", allow_duplicate=True),
        [Input("opponent-goal-button", "n_clicks")],
        [State("game-state-store", "data"),
         State("timer-state-store", "data")],
        prevent_initial_call=True
    )
    def handle_opponent_goal(n_clicks, game_state, timer_state):
        """Erstellt ein Gegner-Tor Event"""
        ctx = callback_context
        
        if not ctx.triggered or not n_clicks:
            return 0
        
        game_id = game_state.get("game_id") if game_state else None
        if not game_id:
            return 0
        
        seconds = timer_state.get("seconds", 0) if timer_state else 0
        # Events nach 50:00 auf 40:00 loggen
        if seconds > 3000:
            seconds = 2400
        
        try:
            from services.api_client import api_client
            event_data = {
                "game_id": game_id,
                "player_id": None,  # Kein Spieler für Gegner-Tor
                "line_number": None,
                "event_type": "goal",
                "game_time": seconds
            }
            print(f"DEBUG: Erstelle Gegner-Tor Event: {event_data}")
            created_event = api_client.create_event(event_data)
            print(f"DEBUG: Gegner-Tor Event erstellt: {created_event}")
            return 1  # Trigger reload
        except Exception as e:
            print(f"Fehler beim Erstellen des Gegner-Tor Events: {e}")
            import traceback
            traceback.print_exc()
            return 0
    
    @app.callback(
        [Output("start-game-play-button", "disabled"),
         Output("finish-game-button", "disabled"),
         Output("timer-state-store", "data", allow_duplicate=True),
         Output("url", "pathname", allow_duplicate=True)],
        [Input("game-state-store", "data"),
         Input("start-game-play-button", "n_clicks"),
         Input("finish-game-button", "n_clicks"),
         Input("update-interval", "n_intervals")],
        [State("timer-state-store", "data"),
         State("url", "pathname")],
        prevent_initial_call=True
    )
    def handle_game_buttons(game_state, start_clicks, finish_clicks, n_intervals, timer_state, pathname):
        """Verwaltet 'Spiel starten' und 'Spiel beenden' Buttons und startet Timer"""
        ctx = callback_context
        timer_state = timer_state or {"seconds": 0, "is_running": False}
        from dash import no_update
        
        # Button enabled/disabled basierend auf Spiel-Auswahl und ob bereits ein Spiel läuft
        game_id = game_state.get("game_id") if game_state else None
        
        # Prüfe ob bereits ein anderes Spiel läuft (nicht das aktuelle)
        has_running_game = False
        if game_id:
            try:
                from services.api_client import api_client
                running_games = api_client.get_games(status="running")
                # Prüfe ob ein anderes Spiel läuft (nicht das aktuelle)
                for running_game in running_games:
                    if running_game.get("id") != game_id:
                        has_running_game = True
                        break
                
                # Prüfe ob das aktuelle Spiel beendet ist
                current_game = api_client.get_game(game_id)
                game_status = current_game.get("status", "pending")
                is_finished = game_status == "finished"
            except:
                is_finished = False
        else:
            is_finished = False
        
        # Start-Button: aktiv wenn Spiel ausgewählt, nicht läuft, kein anderes Spiel läuft, und (nicht beendet oder Timer nicht läuft)
        start_button_disabled = not game_id or timer_state.get("is_running", False) or has_running_game
        # Finish-Button: aktiv wenn Spiel ausgewählt und läuft
        finish_button_disabled = not game_id or not timer_state.get("is_running", False)
        
        # Wenn "Spiel starten" Button geklickt wurde, starte Timer
        if ctx.triggered and "start-game-play-button" in ctx.triggered[0]["prop_id"] and start_clicks:
            if game_id and not has_running_game:
                try:
                    from services.api_client import api_client
                    # Prüfe ob das Spiel beendet ist - wenn ja, setze Status zurück auf "pending"
                    current_game = api_client.get_game(game_id)
                    game_status = current_game.get("status", "pending")
                    if game_status == "finished":
                        # Spiel war beendet, setze Status zurück auf "pending" um es neu starten zu können
                        api_client.update_game_status(game_id, "pending")
                    
                    # Setze Spiel-Status auf "running"
                    api_client.update_game_status(game_id, "running")
                    # Starte Timer - erstelle neues Dictionary, damit Dash die Änderung erkennt
                    timer_state = {
                        "seconds": 0,
                        "is_running": True
                    }
                    print(f"DEBUG: Spiel {game_id} gestartet, Timer läuft (seconds=0, is_running=True)")
                    
                    # WebSocket-Nachricht an Liveticker-Dashboard senden
                    try:
                        from services.websocket_sender import websocket_sender
                        from utils.game_phases import get_game_phase
                        phase = get_game_phase(0)
                        phase_value = phase.value if hasattr(phase, 'value') else str(phase)
                        websocket_sender.send_game_started(game_id)
                        websocket_sender.send_timer_update(game_id, 0, phase_value, True)
                        print(f"DEBUG: WebSocket-Nachricht 'game_started' und 'timer_update' für Spiel {game_id} gesendet")
                    except Exception as e:
                        print(f"WARNUNG: Fehler beim Senden der WebSocket-Nachricht: {e}")
                        import traceback
                        traceback.print_exc()
                    
                    # Update Button-States
                    start_button_disabled = True  # Spiel läuft jetzt
                    finish_button_disabled = False  # Spiel kann beendet werden
                    
                    return start_button_disabled, finish_button_disabled, timer_state, no_update
                except Exception as e:
                    print(f"Fehler beim Starten des Spiels: {e}")
                    import traceback
                    traceback.print_exc()
        
        # Wenn "Spiel beenden" Button geklickt wurde, beende Spiel
        if ctx.triggered and "finish-game-button" in ctx.triggered[0]["prop_id"] and finish_clicks:
            if game_id:
                try:
                    from services.api_client import api_client
                    # Setze Spiel-Status auf "finished"
                    api_client.update_game_status(game_id, "finished")
                    # Stoppe Timer - erstelle neues Dictionary, damit Dash die Änderung erkennt
                    current_seconds = timer_state.get("seconds", 0)
                    timer_state = {
                        "seconds": current_seconds,
                        "is_running": False
                    }
                    print(f"DEBUG: Spiel {game_id} beendet, Timer gestoppt")
                    
                    # WebSocket-Nachricht an Liveticker-Dashboard senden
                    try:
                        from services.websocket_sender import websocket_sender
                        websocket_sender.send_game_status_change(game_id, "finished")
                        print(f"DEBUG: WebSocket-Nachricht 'game_status_change' für Spiel {game_id} gesendet")
                    except Exception as e:
                        print(f"WARNUNG: Fehler beim Senden der WebSocket-Nachricht: {e}")
                        import traceback
                        traceback.print_exc()
                    
                    # Update Button-States
                    start_button_disabled = not game_id or has_running_game
                    finish_button_disabled = True  # Spiel ist beendet
                    
                    # Navigiere zur Startseite
                    return start_button_disabled, finish_button_disabled, timer_state, "/"
                except Exception as e:
                    print(f"Fehler beim Beenden des Spiels: {e}")
                    import traceback
                    traceback.print_exc()
        
        return start_button_disabled, finish_button_disabled, timer_state, no_update
    
    @app.callback(
        Output("score-display-container", "children"),
        [Input("game-state-store", "data"),
         Input("events-store", "data"),
         Input("update-interval", "n_intervals")],
        [State("url", "pathname")]
    )
    def update_score_display(game_state, events, n_intervals, pathname):
        """Zeigt Score-Anzeige: Wygorazzi - Tore - Gegner"""
        if pathname != "/play":
            return html.Div()
        
        game_id = game_state.get("game_id") if game_state else None
        if not game_id:
            return html.Div()
        
        try:
            from services.api_client import api_client
            game = api_client.get_game(game_id)
            opponent_name = game.get("opponent_name", "Unbekannt")
            
            # Berechne Tore aus Events
            events = events or []
            game_players = game.get("players", []) or game.get("game_players", [])
            player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
            
            own_score = 0
            opponent_score = 0
            
            for event in events:
                if event.get("is_deleted", False):
                    continue
                if event.get("event_type") == "goal":
                    player_id = event.get("player_id")
                    if player_id and player_id in player_ids_set:
                        own_score += 1
                    else:
                        opponent_score += 1
            
            return dbc.Row([
                dbc.Col([
                    html.H4("Wygorazzi", className="text-center mb-2", style={"fontSize": "1.5rem", "fontWeight": "bold"})
                ], width=4),
                dbc.Col([
                    html.H2(f"{own_score} - {opponent_score}", className="text-center mb-2", style={"fontSize": "3rem", "fontWeight": "bold"})
                ], width=4),
                dbc.Col([
                    html.H4(opponent_name, className="text-center mb-2", style={"fontSize": "1.5rem", "fontWeight": "bold"})
                ], width=4)
            ], className="mb-4", style={"alignItems": "center"})
        except Exception as e:
            print(f"Fehler beim Aktualisieren der Score-Anzeige: {e}")
            return html.Div()

