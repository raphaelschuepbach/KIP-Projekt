"""
WebSocket-Callbacks für Liveticker-Dashboard
"""
from dash import Input, Output, State, callback_context, html, no_update
from services.websocket_client import WebSocketClient
from services.api_client import api_client


# Globaler WebSocket-Client
ws_client = None


def register_websocket_callbacks(app):
    """Registriert WebSocket-Callbacks"""
    
    
    
    def manage_websocket(pathname, game_id, n_intervals, ws_state):
        """Verwaltet WebSocket-Verbindung - nur auf Liveticker-Seite"""
        global ws_client
        
        # Nur ausführen, wenn wir auf der Liveticker-Seite sind
        if pathname != "/liveticker":
            return ws_state or {"game_id": None, "is_connected": False}
        
        ws_state = ws_state or {"game_id": None, "is_connected": False}
        current_game_id = ws_state.get("game_id")
        
        if game_id and game_id != current_game_id:
            # Trenne alte Verbindung
            if ws_client:
                ws_client.disconnect()
                ws_client = None
            
            # Starte neue Verbindung
            def on_message(data):
                # Update Dash State
                # Wird von Interval-Callback verarbeitet
                print(f"DEBUG: WebSocket-Nachricht empfangen: {data}")
            
            ws_client = WebSocketClient(game_id, on_message)
            ws_client.connect()
            
            return {"game_id": game_id, "is_connected": True}
        
        # Wenn kein Spiel läuft, trenne Verbindung
        if not game_id and ws_client:
            ws_client.disconnect()
            ws_client = None
            return {"game_id": None, "is_connected": False}
        
        return ws_state
    
    
    @app.callback(
        Output("websocket-message-trigger", "data", allow_duplicate=True),
        [Input("websocket-state-store", "data"),
         Input("update-interval", "n_intervals")],
        [State("websocket-message-trigger", "data")],
        prevent_initial_call=True
    )
    def trigger_websocket_update(ws_state, n_intervals, current_trigger):
        """Triggert WebSocket-Update wenn Nachrichten empfangen wurden"""
        global ws_client
        
        if not ws_client or not ws_state or not ws_state.get("is_connected"):
            return current_trigger or 0
        
        # Prüfe ob neue Nachrichten vorhanden sind
        try:
            messages = ws_client.get_pending_messages()
            if messages:
                print(f"DEBUG: WebSocket-Nachrichten empfangen: {len(messages)}")
                for msg in messages:
                    print(f"DEBUG: WebSocket-Nachricht: {msg}")
                return (current_trigger or 0) + 1
        except Exception as e:
            print(f"DEBUG: Fehler beim Abrufen der WebSocket-Nachrichten: {e}")
        
        return current_trigger or 0
    
    @app.callback(
        [Output("liveticker-timer-store", "data", allow_duplicate=True),
         Output("liveticker-score-store", "data", allow_duplicate=True),
         Output("liveticker-timer-interval", "disabled")],
        [Input("websocket-message-trigger", "data"),
         Input("liveticker-game-id-store", "data"),
         Input("liveticker-timer-interval", "n_intervals")],
        [State("liveticker-timer-store", "data"),
         State("liveticker-score-store", "data")],
        prevent_initial_call='initial_duplicate'
    )
    def update_timer_and_score_from_websocket(ws_trigger, game_id, n_intervals, current_timer, current_score):
        """Aktualisiert Timer und Score aus WebSocket-Nachrichten und läuft Timer"""
        global ws_client
        
        if not game_id:
            return (current_timer or {"seconds": 0, "phase": "FIRST_HALF", "is_running": False}), (current_score or {"own": 0, "opponent": 0}), True
        
        timer_data = current_timer or {"seconds": 0, "phase": "FIRST_HALF", "is_running": False}
        score_data = current_score or {"own": 0, "opponent": 0}
        
        # Prüfe ob Timer durch Interval getriggert wurde
        ctx = callback_context
        if ctx.triggered:
            trigger_id = ctx.triggered[0]["prop_id"]
            
            # Timer-Interval getriggert -> Timer inkrementieren
            if "liveticker-timer-interval" in trigger_id and timer_data.get("is_running", False):
                new_seconds = timer_data.get("seconds", 0) + 1
                timer_data = timer_data.copy()
                timer_data["seconds"] = new_seconds
                
                # Phase bestimmen (vereinfacht)
                if new_seconds < 1200:
                    timer_data["phase"] = "FIRST_HALF"
                elif new_seconds < 2400:
                    timer_data["phase"] = "SECOND_HALF"
                else:
                    timer_data["phase"] = "THIRD_HALF"
                
                # Auto-Pause bei 20:00 (1200 Sekunden)
                if new_seconds == 1200:
                    timer_data["is_running"] = False
                    return timer_data, score_data, True
                
                return timer_data, score_data, False
        
        # WebSocket-Nachrichten verarbeiten
        if ws_client:
            try:
                messages = ws_client.get_pending_messages()
                
                for msg in messages:
                    msg_type = msg.get("type")
                    
                    if msg_type == "game_started":
                        # Spiel gestartet -> Timer starten (unabhängig vom Game Interface Timer)
                        timer_data = {
                            "seconds": 0,
                            "phase": "FIRST_HALF",
                            "is_running": True
                        }
                        print(f"DEBUG: Spiel gestartet - Liveticker Timer läuft jetzt (parallel zum Game Interface Timer)")
                        # Timer-Interval wird durch return-Wert aktiviert
                        return timer_data, score_data, False  # Timer läuft, Interval aktivieren
                    
                    elif msg_type == "timer_update":
                        # Timer-Update vom Game Interface
                        timer_data = {
                            "seconds": msg.get("seconds", 0),
                            "phase": msg.get("phase", "FIRST_HALF"),
                            "is_running": msg.get("is_running", False)
                        }
                    
                    elif msg_type == "event_created":
                        # Score wird in timeline-callback berechnet
                        pass
                
            except Exception as e:
                print(f"DEBUG: Fehler beim Verarbeiten der WebSocket-Nachrichten: {e}")
        
        # Timer-Interval aktivieren/deaktivieren basierend auf is_running
        timer_interval_disabled = not timer_data.get("is_running", False)
        
        return timer_data, score_data, timer_interval_disabled

