"""
Callbacks für Liveticker
"""
from dash import Input, Output, State, callback_context, html
import dash_bootstrap_components as dbc
from services.api_client import api_client
from utils.event_types import get_event_display_name, get_event_color


def register_liveticker_callbacks(app):
    """Registriert Liveticker-Callbacks"""
    
    @app.callback(
        [Output("game-select-dropdown", "options"),
         Output("game-select-dropdown", "value")],
        [Input("update-interval", "n_intervals")]
    )
    def update_game_list(n_intervals):
        """Aktualisiert Spiel-Liste"""
        try:
            # Hole laufende Spiele zuerst
            running_games = api_client.get_games(status="running")
            all_games = api_client.get_games()
            
            options = []
            default_value = None
            
            # Laufende Spiele zuerst
            for game in running_games:
                label = f"{game['opponent_name']} ({game['status']})"
                options.append({"label": label, "value": game["id"]})
                if not default_value:
                    default_value = game["id"]
            
            # Andere Spiele
            for game in all_games:
                if game["id"] not in [g["id"] for g in running_games]:
                    label = f"{game['opponent_name']} ({game['status']})"
                    options.append({"label": label, "value": game["id"]})
            
            return options, default_value
        except:
            return [], None
    
    @app.callback(
        [Output("liveticker-event-list", "children"),
         Output("liveticker-events-store", "data")],
        [Input("game-select-dropdown", "value"),
         Input("update-interval", "n_intervals")],
        [State("liveticker-events-store", "data")]
    )
    def update_event_timeline(game_id, n_intervals, current_events):
        """Aktualisiert Event-Timeline"""
        if not game_id:
            return html.Div("Kein Spiel ausgewählt"), []
        
        try:
            events = api_client.get_game_events(game_id)
            
            # Sortiere Events chronologisch (neueste oben)
            events_sorted = sorted(events, key=lambda x: (x.get("game_time", 0), x.get("timestamp", "")), reverse=True)
            
            event_cards = []
            for event in events_sorted:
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
                return html.Div("Noch keine Events", className="text-muted"), events_sorted
            
            return html.Div(event_cards), events_sorted
            
        except Exception as e:
            return html.Div(f"Fehler: {e}", className="text-danger"), []
    
    @app.callback(
        Output("live-game-info", "children"),
        [Input("game-select-dropdown", "value"),
         Input("update-interval", "n_intervals")]
    )
    def update_live_game_info(game_id, n_intervals):
        """Aktualisiert Live-Game-Info"""
        if not game_id:
            return html.Div("Bitte ein Spiel auswählen", className="text-info")
        
        try:
            game = api_client.get_game(game_id)
            stats = api_client.get_statistics(game_id)
            
            # Zeige Spiel-Info
            goals_count = sum(stats.get("player_goals", {}).values())
            
            return html.Div([
                html.H5(f"Gegner: {game.get('opponent_name', 'Unbekannt')}"),
                html.P(f"Status: {game.get('status', 'Unbekannt')}"),
                html.P(f"Tore: {goals_count}")
            ])
        except Exception as e:
            return html.Div(f"Fehler: {e}", className="text-danger")


# Diese Funktion wird in app.py aufgerufen
def register_all_liveticker_callbacks(app):
    register_liveticker_callbacks(app)

