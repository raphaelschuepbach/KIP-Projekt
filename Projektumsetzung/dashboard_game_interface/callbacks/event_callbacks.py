"""
Callbacks für Event-Erfassung
"""
from dash import Input, Output, State, callback_context, html
import dash_bootstrap_components as dbc
from dash.dependencies import ALL
from services.api_client import api_client
from utils.event_types import EventType, get_event_display_name, LINE_COLORS


def register_event_callbacks(app):
    """Registriert Event-Callbacks"""
    
    # Clientside-Callback: Schreibt undo-button Clicks in Store (umgeht Python-Validierung)
    app.clientside_callback(
        """
        function(n_clicks, pathname) {
            if (!pathname || pathname !== '/play') {
                return window.dash_clientside.no_update;
            }
            return n_clicks || 0;
        }
        """,
        Output("undo-button-clicks-store", "data", allow_duplicate=True),
        [Input("undo-button", "n_clicks")],
        [State("url", "pathname")],
        prevent_initial_call='initial_duplicate'
    )
    
    @app.callback(
        Output("events-store", "data"),
        [Input("url", "pathname"),
         Input("event-created-trigger", "data"),
         Input("undo-trigger", "data"),
         Input("update-interval", "n_intervals")],
        [State("game-state-store", "data")]
    )
    def load_events(pathname, event_trigger, undo_trigger, n_intervals, game_state):
        """Lädt Events eines Spiels"""
        if pathname != "/play":
            return []
        
        game_id = game_state.get("game_id") if game_state else None
        if not game_id:
            return []
        
        try:
            events = api_client.get_game_events(game_id)
            return events
        except:
            return []
    
    
    @app.callback(
        Output("event-created-trigger", "data", allow_duplicate=True),
        [Input({"type": "player-event-button", "player_id": ALL, "event_type": ALL}, "n_clicks"),
         Input({"type": "line-event-button", "line_number": ALL, "event_type": ALL}, "n_clicks")],
        [State({"type": "player-event-button", "player_id": ALL, "event_type": ALL}, "id"),
         State({"type": "line-event-button", "line_number": ALL, "event_type": ALL}, "id"),
         State("timer-state-store", "data"),
         State("game-state-store", "data"),
         State("url", "pathname")],
        prevent_initial_call=True
    )
    def handle_event_button_click(player_button_clicks, line_button_clicks, player_button_ids, line_button_ids, timer_state, game_state, pathname):
        """Behandelt Event-Button-Clicks direkt"""
        from dash import no_update
        
        # Prüfe zuerst ob wir auf der Play-Seite sind
        if pathname != "/play":
            return no_update
        
        ctx = callback_context
        if not ctx.triggered:
            return 0
        
        # Prüfe ob Spiel beendet ist - wenn ja, keine Events mehr erlauben
        game_id = game_state.get("game_id") if game_state else None
        if game_id:
            try:
                game = api_client.get_game(game_id)
                game_status = game.get("status", "pending")
                if game_status == "finished":
                    print(f"DEBUG: Spiel {game_id} ist beendet - keine Events mehr erlaubt")
                    return 0
            except:
                pass
        
        trigger_id = ctx.triggered[0]["prop_id"]
        
        # Prüfe ob der Callback durch einen Button-Click getriggert wurde (nicht durch update-interval)
        if "n_clicks" not in trigger_id:
            return 0
        
        # Prüfe ob wirklich ein Button geklickt wurde (n_clicks > 0)
        if "player-event-button" in trigger_id:
            # Finde den geklickten Button
            try:
                import json
                id_json = trigger_id.split(".")[0]
                id_obj = json.loads(id_json)
                player_id = id_obj.get("player_id")
                event_type_str = id_obj.get("event_type")
                
                # Finde den entsprechenden Button in der Liste
                for i, button_id in enumerate(player_button_ids):
                    if (button_id.get("player_id") == player_id and 
                        button_id.get("event_type") == event_type_str):
                        # Prüfe ob dieser Button wirklich geklickt wurde
                        if i < len(player_button_clicks) and player_button_clicks[i] and player_button_clicks[i] > 0:
                            break
                else:
                    # Button wurde nicht gefunden oder nicht geklickt
                    return 0
            except:
                return 0
        
        if "line-event-button" in trigger_id:
            # Finde den geklickten Button
            try:
                import json
                id_json = trigger_id.split(".")[0]
                id_obj = json.loads(id_json)
                line_number = id_obj.get("line_number")
                event_type_str = id_obj.get("event_type")
                
                # Finde den entsprechenden Button in der Liste
                for i, button_id in enumerate(line_button_ids):
                    if (button_id.get("line_number") == line_number and 
                        button_id.get("event_type") == event_type_str):
                        # Prüfe ob dieser Button wirklich geklickt wurde
                        if i < len(line_button_clicks) and line_button_clicks[i] and line_button_clicks[i] > 0:
                            break
                else:
                    # Button wurde nicht gefunden oder nicht geklickt
                    return 0
            except:
                return 0
        
        # Linien-Button geklickt -> erstelle Linien-Event
        if "line-event-button" in trigger_id:
            try:
                import json
                id_json = trigger_id.split(".")[0]
                id_obj = json.loads(id_json)
                line_number = id_obj.get("line_number")
                event_type_str = id_obj.get("event_type")
                
                game_id = game_state.get("game_id") if game_state else None
                
                if game_id and line_number and event_type_str:
                    seconds = timer_state.get("seconds", 0) if timer_state else 0
                    # Events nach 50:00 auf 40:00 loggen
                    if seconds > 3000:
                        seconds = 2400
                    
                    try:
                        event_data = {
                            "game_id": game_id,
                            "player_id": None,  # Kein Spieler für Linien-Events
                            "line_number": line_number,
                            "event_type": event_type_str,
                            "game_time": seconds
                        }
                        print(f"DEBUG: Erstelle Linien-Event: {event_data}")
                        created_event = api_client.create_event(event_data)
                        print(f"DEBUG: Linien-Event erstellt: {created_event}")
                        return 1  # Trigger reload
                    except Exception as e:
                        print(f"Fehler beim Erstellen des Linien-Events: {e}")
                        import traceback
                        traceback.print_exc()
                        return 0
            except Exception as e:
                print(f"Fehler beim Parsen der Linien-Button-ID: {e}")
                import traceback
                traceback.print_exc()
                return 0
        
        # Event-Button geklickt -> erstelle Event direkt
        if "player-event-button" in trigger_id:
            try:
                import json
                id_json = trigger_id.split(".")[0]
                id_obj = json.loads(id_json)
                player_id = id_obj.get("player_id")
                event_type_str = id_obj.get("event_type")
                
                game_id = game_state.get("game_id") if game_state else None
                
                if game_id and player_id and event_type_str:
                    seconds = timer_state.get("seconds", 0) if timer_state else 0
                    # Events nach 50:00 auf 40:00 loggen
                    if seconds > 3000:
                        seconds = 2400
                    
                    # Assist-Logik: Assist kann nur erstellt werden, wenn es ein Tor gibt
                    # Prüfe ob es ein Tor gibt (vor oder nach dem Assist)
                    if event_type_str == "assist":
                        try:
                            existing_events = api_client.get_game_events(game_id)
                            # Suche nach Toren in einem Zeitfenster von ±20 Sekunden
                            has_goal = False
                            for event in existing_events:
                                if (event.get("event_type") == "goal" and 
                                    event.get("game_time", 0) >= max(0, seconds - 20) and
                                    event.get("game_time", 0) <= seconds + 20 and
                                    not event.get("is_deleted", False)):
                                    has_goal = True
                                    break
                            
                            if not has_goal:
                                print(f"DEBUG: Assist kann nicht erstellt werden - kein Tor gefunden")
                                return 0  # Kein Tor gefunden, Assist wird nicht erstellt
                        except Exception as e:
                            print(f"Fehler beim Prüfen der Tor-Assist-Logik: {e}")
                            return 0
                    
                    # Finde line_number für diesen Spieler
                    try:
                        game = api_client.get_game(game_id)
                        players = game.get("players", []) or game.get("game_players", [])
                        player_data = next((p for p in players if (p.get("id") == player_id or p.get("player_id") == player_id)), None)
                        line_number = player_data.get("line_number") if player_data else None
                    except:
                        line_number = None
                    
                    try:
                        # Tor-Assist-Zuordnung: Wenn ein Tor erstellt wird, prüfe ob es einen Assist in den letzten 20 Sekunden gibt
                        assist_timestamp = None
                        if event_type_str == "goal":
                            # Lade vorhandene Events
                            try:
                                existing_events = api_client.get_game_events(game_id)
                                # Suche nach Assists in den letzten 20 Sekunden
                                for event in existing_events:
                                    if (event.get("event_type") == "assist" and 
                                        event.get("game_time", 0) >= max(0, seconds - 20) and
                                        event.get("game_time", 0) <= seconds and
                                        not event.get("is_deleted", False)):
                                        # Verwende den Timestamp des Assists für das Tor
                                        assist_timestamp = event.get("game_time")
                                        break
                            except:
                                pass
                        
                        # Verwende assist_timestamp falls vorhanden, sonst aktuelle Zeit
                        event_game_time = assist_timestamp if assist_timestamp is not None else seconds
                        
                        event_data = {
                            "game_id": game_id,
                            "player_id": player_id,
                            "line_number": line_number,
                            "event_type": event_type_str,
                            "game_time": event_game_time
                        }
                        print(f"DEBUG: Erstelle Event: {event_data}")
                        created_event = api_client.create_event(event_data)
                        print(f"DEBUG: Event erstellt: {created_event}")
                        
                        # Assist-Logik: Assists werden nur manuell erstellt, nicht automatisch
                        # Die Verknüpfung mit Toren erfolgt über den gleichen game_time
                        
                        # HINWEIS: Das Backend sendet bereits automatisch WebSocket-Nachrichten bei Event-Erstellung.
                        # Wir senden hier keine zusätzliche Nachricht, um Doppelungen zu vermeiden.
                        # Der WebSocket-Sender wird nur für Timer-Updates und Spiel-Status verwendet.
                        print(f"DEBUG: Event erfolgreich erstellt. Backend sendet automatisch WebSocket-Nachricht.")
                        
                        return 1  # Trigger reload
                    except Exception as e:
                        print(f"Fehler beim Erstellen des Events: {e}")
                        import traceback
                        traceback.print_exc()
            except Exception as e:
                print(f"Fehler beim Parsen der Button-ID: {e}")
                import traceback
                traceback.print_exc()
        
        return 0
    
    
    # Clientside-Callback: Mappt undo-button-disabled-store auf Button (umgeht Python-Validierung)
    app.clientside_callback(
        """
        function(disabled, pathname) {
            if (!pathname || pathname !== '/play') {
                return window.dash_clientside.no_update;
            }
            return disabled;
        }
        """,
        Output("undo-button", "disabled", allow_duplicate=True),
        [Input("undo-button-disabled-store", "data")],
        [State("url", "pathname")],
        prevent_initial_call='initial_duplicate'
    )
    
    @app.callback(
        [Output("undo-trigger", "data", allow_duplicate=True),
         Output("undo-button-disabled-store", "data", allow_duplicate=True),
         Output("events-store", "data", allow_duplicate=True)],
        [Input("url", "pathname"),  # pathname ZUERST, damit Check so früh wie möglich kommt
         Input("undo-button-clicks-store", "data"),  # Verwende Store statt direktem Button-Input
         Input("events-store", "data")],  # Events als Input hinzufügen, um disabled-Status zu aktualisieren
        [State("game-state-store", "data"),
         State("undo-trigger", "data")],
        prevent_initial_call=True
    )
    def undo_event(pathname, n_clicks, current_events, game_state, current_undo_trigger):
        """Macht letztes Event rückgängig"""
        from dash import no_update
        
        # Prüfe zuerst ob wir auf der Play-Seite sind - wenn nicht, keine Updates
        # WICHTIG: Diese Prüfung muss ZUERST kommen, bevor auf andere Inputs zugegriffen wird
        if not pathname or pathname != "/play":
            return no_update, no_update, no_update
        
        try:
            ctx = callback_context
            
            # Prüfe ob Events vorhanden sind (für disabled-Status)
            events = current_events or []
            has_events = any(not event.get("is_deleted", False) for event in events)
            
            # Prüfe ob der Callback durch den Button-Click getriggert wurde
            if not ctx.triggered:
                # Nur disabled-Status aktualisieren
                return no_update, not has_events, no_update
            
            trigger_id = ctx.triggered[0]["prop_id"] if ctx.triggered else ""
            is_button_click = "undo-button-clicks-store" in trigger_id and n_clicks and n_clicks > 0
            
            # Wenn der Callback nicht durch Button-Click getriggert wurde, nur disabled-Status aktualisieren
            if not is_button_click:
                return no_update, not has_events, no_update
            
            # Nur wenn der Button wirklich geklickt wurde, führe Undo aus
            if not game_state:
                print("DEBUG undo_event: Kein game_state")
                return no_update, not has_events, no_update
            
            game_id = game_state.get("game_id")
            if not game_id:
                print("DEBUG undo_event: Kein game_id")
                return no_update, not has_events, no_update
            
            try:
                print(f"DEBUG undo_event: Rufe undo_latest_event auf für Spiel {game_id}")
                result = api_client.undo_latest_event(game_id)
                print(f"DEBUG undo_event: Undo erfolgreich: {result}")
                
                # Lade Events neu
                try:
                    updated_events = api_client.get_game_events(game_id)
                    print(f"DEBUG undo_event: Events neu geladen: {len(updated_events)} Events")
                    # Aktualisiere beide: undo-trigger (um load_events zu triggern) und events-store direkt
                    new_trigger_value = (current_undo_trigger or 0) + 1
                    # Prüfe ob noch Events vorhanden sind nach Undo
                    has_events_after = any(not event.get("is_deleted", False) for event in updated_events)
                    return new_trigger_value, not has_events_after, updated_events
                except Exception as e:
                    print(f"Fehler beim Neuladen der Events: {e}")
                    import traceback
                    traceback.print_exc()
                    return (current_undo_trigger or 0) + 1, False, no_update
            except Exception as e:
                print(f"Fehler beim Rückgängigmachen: {e}")
                import traceback
                traceback.print_exc()
                return no_update, not has_events, no_update
            
        except Exception as e:
            # Fehler abfangen und no_update zurückgeben
            print(f"WARNUNG: Fehler in undo_event: {e}")
            import traceback
            traceback.print_exc()
            return no_update, no_update, no_update
