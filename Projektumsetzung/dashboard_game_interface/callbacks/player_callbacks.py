"""
Callbacks für Player-Buttons
"""
from dash import Input, Output, State, callback_context, html
import dash_bootstrap_components as dbc
from dash.dependencies import ALL
from dash import no_update
from components.player_buttons import create_player_button_grid
from utils.event_types import EventType, get_event_display_name


def register_player_callbacks(app):
    """Registriert Player-Button-Callbacks"""
    
    @app.callback(
        Output("player-buttons-container", "children"),
        [Input("url", "pathname"),
         Input("game-state-store", "data")]
    )
    def load_player_buttons(pathname, game_state):
        """Lädt Spieler-Buttons für aktuelles Spiel"""
        if pathname != "/play":
            return html.Div()
        
        game_id = game_state.get("game_id") if game_state else None
        if not game_id:
            return html.Div("Kein Spiel ausgewählt")
        
        try:
            from services.api_client import api_client
            game = api_client.get_game(game_id)
            players = game.get("players", [])
            
            if not players:
                return html.Div("Keine Spieler im Spiel")
            
            return create_player_button_grid(players)
        except Exception as e:
            return html.Div(f"Fehler beim Laden der Spieler: {e}", className="text-danger")
    
    
    @app.callback(
        [Output("event-dialog-modal", "is_open"),
         Output("event-type-selected", "data")],
        [Input({"type": "player-event-button", "index": ALL}, "n_clicks"),
         Input("event-dialog-confirm", "n_clicks"),
         Input("event-dialog-cancel", "n_clicks")],
        [State({"type": "player-event-button", "index": ALL}, "id"),
         State("event-dialog-modal", "is_open"),
         State("game-state-store", "data")]
    )
    def handle_event_dialog(button_clicks, confirm_clicks, cancel_clicks, button_ids, is_open, game_state):
        """Öffnet/schließt Event-Dialog"""
        ctx = callback_context
        if not ctx.triggered:
            return False, None
        
        trigger_id = ctx.triggered[0]["prop_id"]
        
        # Spieler-Button geklickt -> öffne Dialog
        if "player-event-button" in trigger_id:
            # Finde geklickten Button
            clicked_idx = None
            for i, click_count in enumerate(button_clicks):
                if click_count and click_count > 0:
                    clicked_idx = i
                    break
            
            if clicked_idx is not None and clicked_idx < len(button_ids):
                player_id = button_ids[clicked_idx]["index"]
                # Setze event-type-selected mit player_id
                return True, {"player_id": player_id, "event_type": None}
        
        # Dialog bestätigt oder abgebrochen
        if "event-dialog-confirm" in trigger_id or "event-dialog-cancel" in trigger_id:
            return False, None
        
        return is_open, None
    
    
    @app.callback(
        Output("event-dialog-body", "children"),
        [Input("event-dialog-modal", "is_open")],
        [State("event-type-selected", "data")]
    )
    def update_event_dialog_body(is_open, event_data):
        """Aktualisiert Event-Dialog-Inhalt"""
        if not is_open:
            return html.Div()
        
        # Event-Typen gruppiert
        primary_events = [
            {"type": EventType.GOAL, "label": "Tor"},
            {"type": EventType.ASSIST, "label": "Assist"}
        ]
        
        basic_events = [
            {"type": EventType.PLUS, "label": "Plus"},
            {"type": EventType.MINUS, "label": "Minus"}
        ]
        
        special_events = [
            {"type": EventType.PENALTY, "label": "Strafe"},
            {"type": EventType.BULLY_WON, "label": "Bully gewonnen"},
            {"type": EventType.BULLY_LOST, "label": "Bully verloren"},
            {"type": EventType.POWERPLAY_PLUS, "label": "Powerplay Plus"},
            {"type": EventType.POWERPLAY_MINUS, "label": "Powerplay Minus"},
            {"type": EventType.BOXPLAY_PLUS, "label": "Boxplay Plus"},
            {"type": EventType.BOXPLAY_MINUS, "label": "Boxplay Minus"},
            {"type": EventType.LINE_PLUS, "label": "Linie Plus"},
            {"type": EventType.LINE_MINUS, "label": "Linie Minus"}
        ]
        
        buttons = []
        
        # Primär-Events
        buttons.append(html.H5("Tore/Assists", className="mt-3 mb-2"))
        for event in primary_events:
            buttons.append(
                dbc.Button(
                    event["label"],
                    id={"type": "event-type-button", "index": event["type"].value},
                    color="primary",
                    className="me-2 mb-2",
                    n_clicks=0
                )
            )
        
        # Basis-Events
        buttons.append(html.H5("Basis", className="mt-3 mb-2"))
        for event in basic_events:
            buttons.append(
                dbc.Button(
                    event["label"],
                    id={"type": "event-type-button", "index": event["type"].value},
                    color="secondary",
                    className="me-2 mb-2",
                    n_clicks=0
                )
            )
        
        # Spezial-Events
        buttons.append(html.H5("Spezial", className="mt-3 mb-2"))
        for event in special_events:
            buttons.append(
                dbc.Button(
                    event["label"],
                    id={"type": "event-type-button", "index": event["type"].value},
                    color="outline-primary",
                    className="me-2 mb-2",
                    size="sm",
                    n_clicks=0
                )
            )
        
        return html.Div(buttons)
    
    
    @app.callback(
        Output("event-type-selected", "data", allow_duplicate=True),
        [Input({"type": "event-type-button", "index": ALL}, "n_clicks")],
        [State({"type": "event-type-button", "index": ALL}, "id"),
         State("event-type-selected", "data")],
        prevent_initial_call=True
    )
    def select_event_type(button_clicks, button_ids, current_data):
        """Wählt Event-Typ aus"""
        ctx = callback_context
        if not ctx.triggered:
            return no_update
        
        # Finde geklickten Button
        clicked_idx = None
        for i, click_count in enumerate(button_clicks):
            if click_count and click_count > 0:
                clicked_idx = i
                break
        
        if clicked_idx is not None and clicked_idx < len(button_ids):
            event_type = button_ids[clicked_idx]["index"]
            # Update current_data mit event_type
            if current_data:
                current_data["event_type"] = event_type
            else:
                current_data = {"event_type": event_type}
            return current_data
        
        return no_update

