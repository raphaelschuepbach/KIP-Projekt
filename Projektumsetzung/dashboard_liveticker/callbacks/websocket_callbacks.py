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
    
    @app.callback(
        Output("websocket-state-store", "data"),
        [Input("game-select-dropdown", "value"),
         Input("update-interval", "n_intervals")],
        [State("websocket-state-store", "data")]
    )
    def manage_websocket(game_id, n_intervals, ws_state):
        """Verwaltet WebSocket-Verbindung"""
        global ws_client
        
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
                pass
            
            ws_client = WebSocketClient(game_id, on_message)
            ws_client.connect()
            
            return {"game_id": game_id, "is_connected": True}
        
        return ws_state
    
    @app.callback(
        [Output("liveticker-event-list", "children", allow_duplicate=True),
         Output("liveticker-events-store", "data", allow_duplicate=True)],
        [Input("websocket-message-trigger", "data")],
        [State("liveticker-game-id-store", "data")],
        prevent_initial_call=True
    )
    def handle_websocket_message(trigger_data, game_id):
        """Behandelt WebSocket-Nachrichten"""
        global ws_client
        
        if not ws_client or not game_id:
            return no_update, no_update
        
        # Hole pending Nachrichten
        messages = ws_client.get_pending_messages()
        
        if not messages:
            return no_update, no_update
        
        # Hole aktuelle Events
        try:
            events = api_client.get_game_events(game_id)
            
            # Aktualisiere Event-Timeline
            from callbacks.liveticker_callbacks import register_liveticker_callbacks
            # Timeline wird von update_event_timeline aktualisiert
            
            return no_update, events
        except:
            return no_update, no_update

