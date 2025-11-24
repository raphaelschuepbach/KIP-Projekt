"""
Callbacks für Navigation und Game-State
"""
from dash import Input, Output, State, callback_context, html, dcc
from dash import no_update
from urllib.parse import parse_qs
import dash_bootstrap_components as dbc
from utils.event_types import get_event_display_name, get_event_color
from typing import Dict, List


def _generate_narrative_report(game: Dict, events: List[Dict], statistics: Dict, player_names: Dict, api_client) -> str:
    """Generiert textbasierte Reporter-Zusammenfassung"""
    
    # Berechne Finalstand
    own_score = 0
    opponent_score = 0
    game_players = game.get("players", []) or game.get("game_players", [])
    player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
    
    active_events = [e for e in events if not e.get("is_deleted", False)]
    active_events.sort(key=lambda x: (x.get("game_time", 0), x.get("timestamp", "")))
    
    for event in active_events:
        if event.get("event_type") == "goal":
            player_id = event.get("player_id")
            if player_id and player_id in player_ids_set:
                own_score += 1
            else:
                opponent_score += 1
    
    # Statistiken
    player_goals = statistics.get("player_goals", {}) or {}
    player_assists = statistics.get("player_assists", {}) or {}
    total_goals = sum(player_goals.values())
    total_assists = sum(player_assists.values())
    
    # Hole Spieler-Namen für alle Spieler-IDs in Statistiken
    all_stat_player_ids = set(list(player_goals.keys()) + list(player_assists.keys()))
    for player_id in all_stat_player_ids:
        if player_id not in player_names:
            try:
                player = api_client.get_player(player_id)
                player_names[player_id] = player.get("name", f"Spieler {player_id}")
            except:
                player_names[player_id] = f"Spieler {player_id}"
    
    # Finde Top-Scorer
    top_scorer = None
    max_goals = 0
    for player_id, goals in player_goals.items():
        if goals > max_goals:
            max_goals = goals
            top_scorer = player_names.get(player_id, f"Spieler {player_id}")
    
    # Analysiere Spielverlauf nach Dritteln
    first_third_goals = len([e for e in active_events if e.get("game_time", 0) < 1200 and e.get("event_type") == "goal" and e.get("player_id") in player_ids_set])
    second_third_goals = len([e for e in active_events if 1200 <= e.get("game_time", 0) < 2400 and e.get("event_type") == "goal" and e.get("player_id") in player_ids_set])
    third_third_goals = len([e for e in active_events if e.get("game_time", 0) >= 2400 and e.get("event_type") == "goal" and e.get("player_id") in player_ids_set])
    
    # Generiere narrativen Text
    narrative = f"Das Spiel gegen {game.get('opponent_name', 'den Gegner')} endete mit einem Ergebnis von {own_score}:{opponent_score} für die Wygorazzi. "
    
    if own_score > opponent_score:
        narrative += f"Ein überzeugender Sieg für das Team, der mit {total_goals} eigenen Toren errungen wurde. "
    elif own_score < opponent_score:
        narrative += f"Trotz einer Niederlage zeigte das Team mit {total_goals} Toren eine respektable Leistung. "
    else:
        narrative += f"Ein spannendes Unentschieden mit {total_goals} Toren auf beiden Seiten. "
    
    # Drittel-Analyse
    if first_third_goals > 0:
        narrative += f"Das erste Drittel begann stark mit {first_third_goals} Tor(en) für die Wygorazzi. "
    else:
        narrative += "Das erste Drittel verlief torlos für die Wygorazzi. "
    
    if second_third_goals > 0:
        narrative += f"Im zweiten Drittel konnte das Team mit {second_third_goals} weiteren Tor(en) die Führung ausbauen. "
    
    if third_third_goals > 0:
        narrative += f"Das dritte Drittel brachte nochmals {third_third_goals} Tor(e) für die Wygorazzi. "
    
    # Top-Scorer
    if top_scorer and max_goals > 0:
        narrative += f"Besonders hervorzuheben ist die Leistung von {top_scorer}, der mit {max_goals} Tor(en) der beste Torschütze des Spiels war. "
    
    # Assists
    if total_assists > 0:
        narrative += f"Insgesamt wurden {total_assists} Assists verzeichnet, was die gute Teamarbeit unterstreicht. "
    
    # Tore chronologisch
    goal_events = [e for e in active_events if e.get("event_type") == "goal" and e.get("player_id") in player_ids_set]
    if goal_events:
        narrative += "\n\nDie Tore fielen zu folgenden Zeitpunkten: "
        for i, event in enumerate(goal_events[:5], 1):  # Maximal 5 Tore detailliert
            game_time = event.get("game_time", 0)
            minutes = game_time // 60
            seconds = game_time % 60
            player_id = event.get("player_id")
            player_name = player_names.get(player_id, f"Spieler {player_id}")
            narrative += f"{i}. Tor in der {minutes}. Minute durch {player_name}. "
        if len(goal_events) > 5:
            narrative += f"Zusätzlich wurden noch {len(goal_events) - 5} weitere Tore erzielt. "
    
    return narrative


def register_navigation_callbacks(app):
    """Registriert Navigation-Callbacks"""
    
    # Clientside-Callback: Schreibt start-game-play-button Clicks in Store (umgeht Python-Validierung)
    app.clientside_callback(
        """
        function(n_clicks, pathname) {
            if (!pathname || pathname !== '/play') {
                return window.dash_clientside.no_update;
            }
            return n_clicks || 0;
        }
        """,
        Output("start-game-play-button-clicks-store", "data", allow_duplicate=True),
        [Input("start-game-play-button", "n_clicks")],
        [State("url", "pathname")],
        prevent_initial_call='initial_duplicate'
    )
    
    # Clientside-Callback: Schreibt finish-game-button Clicks in Store (umgeht Python-Validierung)
    app.clientside_callback(
        """
        function(n_clicks, pathname) {
            if (!pathname || pathname !== '/play') {
                return window.dash_clientside.no_update;
            }
            return n_clicks || 0;
        }
        """,
        Output("finish-game-button-clicks-store", "data", allow_duplicate=True),
        [Input("finish-game-button", "n_clicks")],
        [State("url", "pathname")],
        prevent_initial_call='initial_duplicate'
    )
    
    # Clientside-Callback: Mappt start-game-play-button-disabled-store auf Button (umgeht Python-Validierung)
    app.clientside_callback(
        """
        function(disabled, pathname) {
            if (!pathname || pathname !== '/play') {
                return window.dash_clientside.no_update;
            }
            return disabled;
        }
        """,
        Output("start-game-play-button", "disabled", allow_duplicate=True),
        [Input("start-game-play-button-disabled-store", "data")],
        [State("url", "pathname")],
        prevent_initial_call='initial_duplicate'
    )
    
    # Clientside-Callback: Mappt finish-game-button-disabled-store auf Button (umgeht Python-Validierung)
    app.clientside_callback(
        """
        function(disabled, pathname) {
            if (!pathname || pathname !== '/play') {
                return window.dash_clientside.no_update;
            }
            return disabled;
        }
        """,
        Output("finish-game-button", "disabled", allow_duplicate=True),
        [Input("finish-game-button-disabled-store", "data")],
        [State("url", "pathname")],
        prevent_initial_call='initial_duplicate'
    )
    
    # Callback zum Anzeigen/Verstecken der Spiel-Komponenten
    @app.callback(
        [Output("offline-indicator", "style", allow_duplicate=True),
         Output("game-selection-dropdown", "style", allow_duplicate=True),
         Output("score-display-container", "style", allow_duplicate=True),
         Output("timer-container", "style", allow_duplicate=True),
         Output("line-buttons-container", "style", allow_duplicate=True),
         Output("player-buttons-container", "style", allow_duplicate=True),
         Output("event-list-container", "style", allow_duplicate=True),
         Output("start-game-play-button", "style", allow_duplicate=True),
         Output("finish-game-button", "style", allow_duplicate=True),
         Output("opponent-goal-button", "style", allow_duplicate=True),
         Output("undo-button", "style", allow_duplicate=True),
         Output("event-dialog-modal", "style", allow_duplicate=True),
         Output("event-dialog-cancel", "style", allow_duplicate=True),
         Output("event-dialog-confirm", "style", allow_duplicate=True)],
        [Input("url", "pathname")],
        prevent_initial_call='initial_duplicate'
    )
    def toggle_play_components(pathname):
        """Zeigt/versteckt Spiel-Komponenten basierend auf der aktuellen Seite"""
        if pathname == "/play":
            return ({"display": "block"}, {"display": "block"}, {"display": "block"}, {"display": "block"}, 
                   {"display": "block"}, {"display": "block"}, {"display": "block"}, {"display": "block"}, 
                   {"display": "block"}, {"display": "block"}, {"display": "block"}, {"display": "block"}, 
                   {"display": "block"}, {"display": "block"})
        else:
            return ({"display": "none"}, {"display": "none"}, {"display": "none"}, {"display": "none"}, 
                   {"display": "none"}, {"display": "none"}, {"display": "none"}, {"display": "none"}, 
                   {"display": "none"}, {"display": "none"}, {"display": "none"}, {"display": "none"}, 
                   {"display": "none"}, {"display": "none"})
    
    @app.callback(
        [Output("game-selection-dropdown", "options"),
         Output("game-selection-dropdown", "value")],
        [Input("url", "pathname")]
    )
    def load_games_dropdown(pathname):
        """Lädt alle Spiele für Dropdown"""
        try:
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
        except Exception as e:
            # Fehler abfangen und Standardwerte zurückgeben
            print(f"WARNUNG: Fehler in load_games_dropdown: {e}")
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
        try:
            if pathname != "/play" or not game_id:
                return no_update, no_update
            
            try:
                game_id_int = int(game_id)
                return {"game_id": game_id_int}, f"?game_id={game_id_int}"
            except:
                return no_update, no_update
        except Exception as e:
            # Fehler abfangen und no_update zurückgeben
            print(f"WARNUNG: Fehler in update_game_from_dropdown: {e}")
            return no_update, no_update
    
    @app.callback(
        Output("game-state-store", "data"),
        [Input("url", "pathname"),
         Input("url", "search")]
    )
    def update_game_state(pathname, search):
        """Aktualisiert Game-State aus URL"""
        try:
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
        except Exception as e:
            # Fehler abfangen und Standardwert zurückgeben
            print(f"WARNUNG: Fehler in update_game_state: {e}")
            return {"game_id": None}
    
    
    @app.callback(
        Output("event-list-container", "children", allow_duplicate=True),
        [Input("events-store", "data"),
         Input("update-interval", "n_intervals"),
         Input("url", "pathname")],
        prevent_initial_call='initial_duplicate'
    )
    def display_event_list(events, n_intervals, pathname):
        """Zeigt Event-Liste an"""
        try:
            # Wenn wir nicht auf der /play Seite sind, gib no_update zurück
            if pathname != "/play":
                return no_update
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
        except Exception as e:
            # Fehler abfangen und no_update zurückgeben
            print(f"WARNUNG: Fehler in display_event_list: {e}")
            return no_update
    
    
    
    @app.callback(
        Output("opponent-goal-button", "disabled", allow_duplicate=True),
        [Input("game-state-store", "data"),
         Input("timer-state-store", "data"),
         Input("url", "pathname")],
        prevent_initial_call='initial_duplicate'
    )
    def update_opponent_goal_button(game_state, timer_state, pathname):
        """Aktualisiert Gegner-Tor-Button State"""
        # Wenn wir nicht auf der /play Seite sind, gib no_update zurück
        if pathname != "/play":
            return no_update
        
        game_id = game_state.get("game_id") if game_state else None
        timer_state = timer_state or {"is_running": False}
        is_running = timer_state.get("is_running", False)
        
        # Button nur aktiv wenn Spiel ausgewählt und läuft
        return not (game_id and is_running)
    
    @app.callback(
        Output("event-created-trigger", "data", allow_duplicate=True),
        [Input("url", "pathname"),  # pathname ZUERST, damit Check so früh wie möglich kommt
         Input("opponent-goal-button", "n_clicks")],
        [State("game-state-store", "data"),
         State("timer-state-store", "data")],
        prevent_initial_call=True
    )
    def handle_opponent_goal(pathname, n_clicks, game_state, timer_state):
        """Erstellt ein Gegner-Tor Event"""
        # Wenn wir nicht auf der /play Seite sind, gib no_update zurück
        # WICHTIG: Diese Prüfung muss ZUERST kommen, bevor auf andere Inputs zugegriffen wird
        if not pathname or pathname != "/play":
            return no_update
        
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
        [Output("start-game-play-button-disabled-store", "data", allow_duplicate=True),
         Output("finish-game-button-disabled-store", "data", allow_duplicate=True),
         Output("timer-state-store", "data", allow_duplicate=True),
         Output("url", "pathname", allow_duplicate=True)],
        [Input("url", "pathname"),  # pathname ZUERST, damit Check so früh wie möglich kommt
         Input("game-state-store", "data"),
         Input("start-game-play-button-clicks-store", "data"),  # Verwende Store statt direktem Button-Input
         Input("finish-game-button-clicks-store", "data"),  # Verwende Store statt direktem Button-Input
         Input("update-interval", "n_intervals")],
        [State("timer-state-store", "data")],
        prevent_initial_call=True
    )
    def handle_game_buttons(pathname, game_state, start_clicks, finish_clicks_store, n_intervals, timer_state):
        """Verwaltet 'Spiel starten' und 'Spiel beenden' Buttons und startet Timer"""
        from dash import no_update
        
        # Prüfe zuerst ob wir auf der /play Seite sind - wenn nicht, gib no_update zurück
        # Das verhindert, dass Dash versucht, auf start-game-play-button zuzugreifen
        # WICHTIG: Diese Prüfung muss ZUERST kommen, bevor auf andere Inputs zugegriffen wird
        if not pathname or pathname != "/play":
            return no_update, no_update, no_update, no_update
        
        ctx = callback_context
        timer_state = timer_state or {"seconds": 0, "is_running": False}
        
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
        if ctx.triggered and "start-game-play-button-clicks-store" in ctx.triggered[0]["prop_id"] and start_clicks:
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
        finish_clicks = finish_clicks_store or 0
        if ctx.triggered and "finish-game-button-clicks-store" in ctx.triggered[0]["prop_id"] and finish_clicks > 0:
            if game_id:
                try:
                    from services.api_client import api_client
                    # Setze Spiel-Status auf "finished"
                    api_client.update_game_status(game_id, "finished")
                    
                    # Generiere und speichere Spielzusammenfassung
                    try:
                        # Hole Spiel-Daten
                        game = api_client.get_game(game_id)
                        events = api_client.get_game_events(game_id)
                        statistics = api_client.get_statistics(game_id)
                        
                        # Hole Spieler-Namen
                        game_players = game.get("players", []) or game.get("game_players", [])
                        player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
                        player_names = {}
                        for player_id in player_ids_set:
                            try:
                                player = api_client.get_player(player_id)
                                player_names[player_id] = player.get("name", f"Spieler {player_id}")
                            except:
                                player_names[player_id] = f"Spieler {player_id}"
                        
                        # Generiere narrativen Text (mit ChatGPT falls verfügbar)
                        try:
                            # Versuche ChatGPT-Import (aus dashboard_liveticker)
                            chatgpt_generator = None
                            try:
                                import sys
                                from pathlib import Path
                                # Füge dashboard_liveticker zum Pfad hinzu
                                liveticker_path = Path(__file__).parent.parent.parent / "dashboard_liveticker"
                                if str(liveticker_path) not in sys.path:
                                    sys.path.insert(0, str(liveticker_path))
                                from services.chatgpt_generator import chatgpt_generator
                                print(f"DEBUG: ChatGPT-Generator geladen: {chatgpt_generator.enabled if chatgpt_generator else False}")
                            except Exception as import_error:
                                print(f"DEBUG: ChatGPT-Generator nicht verfügbar: {import_error}")
                                chatgpt_generator = None
                            
                            # Generiere Basis-Zusammenfassung
                            base_narrative = _generate_narrative_report(game, events, statistics, player_names, api_client)
                            narrative_text = base_narrative
                            
                            # Versuche ChatGPT-Generierung (falls aktiviert)
                            if chatgpt_generator and chatgpt_generator.enabled:
                                try:
                                    print("DEBUG: Versuche ChatGPT-Generierung...")
                                    chatgpt_text = chatgpt_generator.generate_narrative(
                                        game, events, statistics, player_names, base_narrative
                                    )
                                    if chatgpt_text:
                                        narrative_text = chatgpt_text
                                        print("DEBUG: ChatGPT-Zusammenfassung erfolgreich generiert")
                                    else:
                                        print("DEBUG: ChatGPT hat keinen Text zurückgegeben, verwende Standard")
                                except Exception as e:
                                    print(f"DEBUG: ChatGPT-Generierung fehlgeschlagen, verwende Standard-Text: {e}")
                                    import traceback
                                    traceback.print_exc()
                            else:
                                print(f"DEBUG: ChatGPT nicht aktiviert (enabled={chatgpt_generator.enabled if chatgpt_generator else False})")
                            
                            # Speichere Zusammenfassung in Datenbank
                            api_client.save_narrative_summary(game_id, narrative_text)
                            print(f"DEBUG: Spielzusammenfassung für Spiel {game_id} generiert und gespeichert")
                        except Exception as e:
                            print(f"WARNUNG: Fehler beim Generieren der Spielzusammenfassung: {e}")
                            import traceback
                            traceback.print_exc()
                    except Exception as e:
                        print(f"WARNUNG: Fehler beim Generieren/Speichern der Zusammenfassung: {e}")
                    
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
        Output("score-display-container", "children", allow_duplicate=True),
        [Input("game-state-store", "data"),
         Input("events-store", "data"),
         Input("update-interval", "n_intervals")],
        [State("url", "pathname")],
        prevent_initial_call='initial_duplicate'
    )
    def update_score_display(game_state, events, n_intervals, pathname):
        """Zeigt Score-Anzeige: Wygorazzi - Tore - Gegner"""
        try:
            if pathname != "/play":
                return no_update
            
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
        except Exception as e:
            # Fehler abfangen und no_update zurückgeben
            print(f"WARNUNG: Fehler in update_score_display: {e}")
            return no_update

