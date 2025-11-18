"""
Callbacks für Player-Buttons
"""
from dash import Input, Output, State, callback_context, html
import dash_bootstrap_components as dbc
from dash.dependencies import ALL
from dash import no_update
from components.player_buttons import create_players_by_line
from components.line_buttons import create_line_buttons
from utils.event_types import EventType, get_event_display_name


def register_player_callbacks(app):
    """Registriert Player-Button-Callbacks"""
    
    @app.callback(
        Output("player-buttons-container", "children", allow_duplicate=True),
        [Input("url", "pathname"),
         Input("game-state-store", "data"),
         Input("events-store", "data"),
         Input("event-created-trigger", "data"),
         Input("undo-trigger", "data"),
         Input("update-interval", "n_intervals")],
        prevent_initial_call='initial_duplicate'
    )
    def load_player_buttons(pathname, game_state, events, event_trigger, undo_trigger, n_intervals):
        """Lädt Spieler-Buttons für aktuelles Spiel mit Event-Zählung"""
        from dash import callback_context, no_update
        
        ctx = callback_context
        
        if pathname != "/play":
            return no_update
        
        game_id = game_state.get("game_id") if game_state else None
        if not game_id:
            return html.Div("Kein Spiel ausgewählt", className="text-muted")
        
        try:
            from services.api_client import api_client
            game = api_client.get_game(game_id)
            
            # Prüfe ob Spiel beendet ist
            game_status = game.get("status", "pending")
            is_finished = game_status == "finished"
            print(f"DEBUG: load_player_buttons: Game geladen: {game}")  # Debug-Output
            
            # Spieler können in game.players oder game.game_players sein
            players = game.get("players", []) or game.get("game_players", [])
            
            print(f"DEBUG: load_player_buttons: Spieler gefunden: {len(players) if players else 0}")  # Debug-Output
            print(f"DEBUG: load_player_buttons: Spieler-Daten: {players}")  # Debug-Output
            
            if not players:
                return html.Div("Keine Spieler im Spiel", className="text-muted")
            
            # Prüfe ob der Callback durch event-created-trigger oder undo-trigger getriggert wurde
            # Wenn ja, lade Events direkt vom Server, um sicherzustellen, dass wir die neuesten Events haben
            trigger_id = ctx.triggered[0]["prop_id"] if ctx.triggered else ""
            if "event-created-trigger" in trigger_id or "undo-trigger" in trigger_id:
                print(f"DEBUG: load_player_buttons: Event-Trigger erkannt, lade Events direkt vom Server")
                try:
                    events = api_client.get_game_events(game_id)
                    print(f"DEBUG: load_player_buttons: Events direkt vom Server geladen: {len(events)} Events")
                except Exception as e:
                    print(f"DEBUG: Fehler beim Laden der Events vom Server: {e}")
                    events = events or []
            else:
                # Verwende Events aus events-store
                events = events or []
            
            # Berechne Event-Zählung pro Spieler
            player_event_counts = {}  # player_id -> {event_type: count}
            for event in events:
                if event.get("is_deleted", False):
                    continue
                player_id = event.get("player_id")
                event_type = event.get("event_type")
                if player_id is not None and event_type:
                    # Stelle sicher, dass player_id ein Integer ist für konsistenten Vergleich
                    try:
                        player_id = int(player_id)
                    except (ValueError, TypeError):
                        continue
                    
                    if player_id not in player_event_counts:
                        player_event_counts[player_id] = {}
                    player_event_counts[player_id][event_type] = player_event_counts[player_id].get(event_type, 0) + 1
            
            print(f"DEBUG: load_player_buttons: Event-Zählung berechnet: {player_event_counts}")  # Debug-Output
            
            # Wenn players nur player_id hat, lade vollständige Spieler-Daten
            enriched_players = []
            for player in players:
                # Prüfe ob player_id vorhanden ist
                player_id = player.get("id") or player.get("player_id")
                if player_id is not None:
                    # Stelle sicher, dass player_id ein Integer ist für konsistenten Vergleich
                    try:
                        player_id = int(player_id)
                    except (ValueError, TypeError):
                        print(f"WARNUNG: Ungültige player_id: {player_id}")
                        continue
                    
                    # Versuche vollständige Spieler-Daten zu laden
                    try:
                        full_player = api_client.get_player(player_id)
                        # Merge mit game player data (line_number, etc.)
                        enriched_player = {
                            "id": full_player.get("id"),
                            "player_id": player_id,
                            "name": full_player.get("name"),
                            "role": full_player.get("role", "field_player"),
                            "line_number": player.get("line_number"),
                            "event_counts": player_event_counts.get(player_id, {})
                        }
                        enriched_players.append(enriched_player)
                    except:
                        # Fallback: verwende vorhandene Daten
                        enriched_player = {
                            "id": player_id,
                            "player_id": player_id,
                            "name": player.get("name", f"Spieler {player_id}"),
                            "role": player.get("role", "field_player"),
                            "line_number": player.get("line_number"),
                            "event_counts": player_event_counts.get(player_id, {})
                        }
                        enriched_players.append(enriched_player)
                else:
                    # Player hat bereits vollständige Daten
                    player_id = player.get("id") or player.get("player_id")
                    if player_id is not None:
                        try:
                            player_id = int(player_id)
                        except (ValueError, TypeError):
                            player_id = None
                    if player_id is not None:
                        player["event_counts"] = player_event_counts.get(player_id, {})
                        enriched_players.append(player)
            
            print(f"DEBUG: load_player_buttons: Enriched players: {enriched_players}")  # Debug-Output
            
            return create_players_by_line(enriched_players, is_finished=is_finished)
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Laden der Spieler: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return html.Div(f"Fehler beim Laden der Spieler: {e}", className="text-danger")
    
    
    @app.callback(
        [Output("event-dialog-modal", "is_open"),
         Output("event-type-selected", "data")],
        [Input({"type": "player-event-button", "index": ALL}, "n_clicks"),
         Input("event-dialog-confirm", "n_clicks"),
         Input("event-dialog-cancel", "n_clicks"),
         Input("url", "pathname")],
        [State({"type": "player-event-button", "index": ALL}, "id"),
         State("event-dialog-modal", "is_open"),
         State("game-state-store", "data")]
    )
    def handle_event_dialog(button_clicks, confirm_clicks, cancel_clicks, pathname, button_ids, is_open, game_state):
        """Öffnet/schließt Event-Dialog"""
        # Wenn wir nicht auf der /play Seite sind, gib no_update zurück
        if pathname != "/play":
            return no_update, no_update
        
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
        [Input("event-dialog-modal", "is_open"),
         Input("url", "pathname")],
        [State("event-type-selected", "data")]
    )
    def update_event_dialog_body(is_open, pathname, event_data):
        """Aktualisiert Event-Dialog-Inhalt"""
        # Wenn wir nicht auf der /play Seite sind, gib no_update zurück
        if pathname != "/play":
            return no_update
        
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
         State("event-type-selected", "data"),
         State("url", "pathname")],
        prevent_initial_call=True
    )
    def select_event_type(button_clicks, button_ids, current_data, pathname):
        """Wählt Event-Typ aus"""
        # Prüfe zuerst ob wir auf der Play-Seite sind
        if pathname != "/play":
            return no_update
        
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
    
    @app.callback(
        Output("line-buttons-container", "children", allow_duplicate=True),
        [Input("url", "pathname"),
         Input("game-state-store", "data"),
         Input("timer-state-store", "data"),
         Input("events-store", "data"),
         Input("event-created-trigger", "data"),
         Input("undo-trigger", "data"),
         Input("update-interval", "n_intervals")],
        prevent_initial_call='initial_duplicate'
    )
    def load_line_buttons(pathname, game_state, timer_state, events, event_trigger, undo_trigger, n_intervals):
        """Lädt Linien-Buttons für aktuelles Spiel mit Statistiken"""
        from dash import callback_context, no_update
        
        ctx = callback_context
        
        if pathname != "/play":
            return no_update
        
        game_id = game_state.get("game_id") if game_state else None
        timer_state = timer_state or {"is_running": False}
        is_running = timer_state.get("is_running", False)
        
        # Buttons nur aktiv wenn Spiel ausgewählt und läuft
        if not game_id or not is_running:
            return html.Div("Warten auf Spielstart...", className="text-muted")
        
        # Prüfe ob Spiel beendet ist
        is_finished = False
        if game_id:
            try:
                from services.api_client import api_client
                game = api_client.get_game(game_id)
                game_status = game.get("status", "pending")
                is_finished = game_status == "finished"
                
                # Prüfe ob der Callback durch event-created-trigger oder undo-trigger getriggert wurde
                # Wenn ja, lade Events direkt vom Server, um sicherzustellen, dass wir die neuesten Events haben
                trigger_id = ctx.triggered[0]["prop_id"] if ctx.triggered else ""
                if "event-created-trigger" in trigger_id or "undo-trigger" in trigger_id:
                    print(f"DEBUG: load_line_buttons: Event-Trigger erkannt, lade Events direkt vom Server")
                    try:
                        events = api_client.get_game_events(game_id)
                        print(f"DEBUG: load_line_buttons: Events direkt vom Server geladen: {len(events)} Events")
                    except Exception as e:
                        print(f"DEBUG: Fehler beim Laden der Events vom Server: {e}")
                        events = events or []
                else:
                    # Verwende Events aus events-store
                    events = events or []
            except:
                events = events or []
        
        # Berechne Linien-Statistiken
        events = events or []
        line_stats = {}  # {line_number: {"plus": count, "minus": count}}
        
        for event in events:
            if event.get("is_deleted", False):
                continue
            event_type = event.get("event_type")
            line_number = event.get("line_number")
            
            if line_number and event_type in ["line_plus", "line_minus"]:
                if line_number not in line_stats:
                    line_stats[line_number] = {"plus": 0, "minus": 0}
                
                if event_type == "line_plus":
                    line_stats[line_number]["plus"] += 1
                elif event_type == "line_minus":
                    line_stats[line_number]["minus"] += 1
        
        return create_line_buttons(is_finished=is_finished, line_stats=line_stats)

