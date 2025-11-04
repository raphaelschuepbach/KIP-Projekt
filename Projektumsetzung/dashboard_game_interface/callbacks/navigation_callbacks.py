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
        Output("url", "pathname", allow_duplicate=True),
        [Input("finish-game-button", "n_clicks")],
        [State("game-state-store", "data")],
        prevent_initial_call=True
    )
    def finish_game(n_clicks, game_state):
        """Beendet Spiel und navigiert zu Zusammenfassung"""
        if not n_clicks or not game_state:
            return no_update
        
        game_id = game_state.get("game_id")
        if game_id:
            try:
                from services.api_client import api_client
                api_client.update_game_status(game_id, "finished")
                return "/summary"
            except Exception as e:
                print(f"Fehler beim Beenden des Spiels: {e}")
        
        return no_update

