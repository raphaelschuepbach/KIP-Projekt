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
    
    @app.callback(
        Output("events-store", "data"),
        [Input("url", "pathname"),
         Input("event-created-trigger", "n_clicks"),
         Input("undo-trigger", "n_clicks"),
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
        Output("event-created-trigger", "n_clicks"),
        [Input({"type": "player-event-button", "index": ALL}, "n_clicks"),
         Input("event-dialog-confirm", "n_clicks")],
        [State({"type": "player-event-button", "index": ALL}, "id"),
         State("event-type-selected", "data"),
         State("timer-state-store", "data"),
         State("game-state-store", "data")]
    )
    def handle_event_button_click(button_clicks, confirm_clicks, button_ids, event_type, timer_state, game_state):
        """Behandelt Spieler-Button-Clicks und Event-Erfassung"""
        ctx = callback_context
        if not ctx.triggered:
            return 0
        
        trigger_id = ctx.triggered[0]["prop_id"]
        
        # Spieler-Button geklickt -> öffne Event-Dialog
        if "player-event-button" in trigger_id:
            # Dialog wird separat gehandhabt
            return 0
        
        # Event-Dialog bestätigt
        if "event-dialog-confirm" in trigger_id and event_type and game_state:
            game_id = game_state.get("game_id")
            player_id = event_type.get("player_id")
            line_number = event_type.get("line_number")
            event_type_str = event_type.get("event_type")
            
            if game_id and event_type_str:
                seconds = timer_state.get("seconds", 0) if timer_state else 0
                # Events nach 50:00 auf 40:00 loggen
                if seconds > 3000:
                    seconds = 2400
                
                try:
                    event_data = {
                        "game_id": game_id,
                        "player_id": player_id,
                        "line_number": line_number,
                        "event_type": event_type_str,
                        "game_time": seconds
                    }
                    api_client.create_event(event_data)
                    return 1  # Trigger reload
                except Exception as e:
                    print(f"Fehler beim Erstellen des Events: {e}")
        
        return 0
    
    
    @app.callback(
        Output("undo-trigger", "n_clicks"),
        [Input("undo-button", "n_clicks")],
        [State("game-state-store", "data")]
    )
    def undo_event(n_clicks, game_state):
        """Macht letztes Event rückgängig"""
        if not n_clicks or not game_state:
            return 0
        
        game_id = game_state.get("game_id")
        if game_id:
            try:
                api_client.undo_latest_event(game_id)
                return n_clicks  # Trigger reload
            except Exception as e:
                print(f"Fehler beim Rückgängigmachen: {e}")
        
        return 0
