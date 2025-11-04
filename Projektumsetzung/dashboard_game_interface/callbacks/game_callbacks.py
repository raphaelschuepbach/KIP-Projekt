"""
Callbacks für Spiel-Management
"""
from dash import Input, Output, State, callback_context, html, dcc
from dash.dependencies import ALL
from dash import no_update
import dash_bootstrap_components as dbc
from services.api_client import api_client
from datetime import datetime
from layout.game_setup_layout import create_player_selection_card


def register_game_callbacks(app):
    """Registriert Game-Callbacks"""
    
    @app.callback(
        [Output("players-store", "data"),
         Output("player-selection-container", "children")],
        [Input("url", "pathname")],
        prevent_initial_call=False  # Wichtig: Callback auch beim ersten Laden ausführen
    )
    def load_players(pathname):  # pyright: ignore[reportUnusedFunction]
        """Lädt Spieler-Liste beim Seitenaufruf"""
        print(f"DEBUG: load_players aufgerufen mit pathname: {pathname}")  # Debug-Output
        
        # Nur auf Setup-Seite laden; sonst Zustand/Anzeige nicht überschreiben
        # Normalisiere Pfad (trailing slash entfernen, leere Werte als "/" behandeln)
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        print(f"DEBUG: Normalisierter Pfad: {_p}")  # Debug-Output
        if _p not in ("/", "/setup"):
            print(f"DEBUG: Pfad nicht / oder /setup, return no_update")  # Debug-Output
            return no_update, no_update
        
        try:
            print(f"DEBUG: Versuche Spieler vom Backend zu laden...")  # Debug-Output
            print(f"DEBUG: BACKEND_URL: {api_client.base_url}")  # Debug-Output
            players = api_client.get_players()
            print(f"DEBUG: Spieler geladen: {players}")  # Debug-Output
            print(f"DEBUG: Anzahl Spieler: {len(players) if players else 0}")  # Debug-Output
            if not players:
                return [], [html.Div("Keine Spieler gefunden.", className="text-muted")]
            player_cards = []
            
            for player in players:
                # Stelle sicher, dass role ein String ist (falls es ein Enum ist)
                role_value = player.get("role")
                if hasattr(role_value, "value"):
                    role_value = role_value.value
                elif hasattr(role_value, "name"):
                    role_value = role_value.name.lower()
                
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=str(role_value),
                    is_selected=False
                )
                player_cards.append(card)
            
            return players, player_cards
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Laden der Spieler: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return [], [html.Div(f"Fehler beim Laden der Spieler: {e}", className="text-danger")]
    
    
    @app.callback(
        Output("selected-players-store", "data"),
        [Input({"type": "player-checkbox", "index": ALL}, "value"),
         Input({"type": "line-chip", "index": ALL}, "n_clicks")],
        [State({"type": "player-checkbox", "index": ALL}, "id"),
         State("selected-players-store", "data"),
         State("players-store", "data")]
    )
    def update_selected_players(checkboxes, chip_clicks, checkbox_ids, current_selected, players):
        """Aktualisiert Auswahl der Spieler und Linienzuordnung"""
        ctx = callback_context
        
        if not ctx.triggered:
            return current_selected or {}
        
        trigger_id = ctx.triggered[0]["prop_id"]
        
        # Finde welche Checkbox geklickt wurde
        selected_players = current_selected.copy() if current_selected else {}
        
        # Update Checkbox-States (value True/False)
        for i, cb_id in enumerate(checkbox_ids):
            player_id = cb_id["index"]
            is_checked = bool(checkboxes[i]) if i < len(checkboxes) else False
            
            if is_checked:
                if player_id not in selected_players:
                    # Finde Spieler-Rolle
                    player = next((p for p in players if p["id"] == player_id), None)
                    if player and player["role"] == "field_player":
                        selected_players[player_id] = 1  # Default: Linie 1
                    else:
                        selected_players[player_id] = None  # Torhüter
            else:
                selected_players.pop(player_id, None)
        
        # Update Linienzuordnung bei Chip-Click
        if "line-chip" in trigger_id:
            # trigger_id Format: {"type":"line-chip","index":"<player_id>-<line_num>"}.n_clicks
            try:
                prop = ctx.triggered[0]["prop_id"]
                # Extract the dict id part before '.n_clicks'
                id_json = prop.split(".")[0]
                # Dash serializes dict IDs to JSON; use eval-safe replace to parse
                import json
                id_obj = json.loads(id_json)
                idx = id_obj.get("index", "")
                parts = str(idx).split("-")
                if len(parts) == 2:
                    p_id = int(parts[0])
                    line_num = int(parts[1])
                    if p_id in selected_players:
                        selected_players[p_id] = line_num
            except Exception:
                pass
        
        return selected_players
    
    
    @app.callback(
        [Output("start-game-button", "disabled"),
         Output("game-id-store", "data")],
        [Input("opponent-name-input", "value"),
         Input("selected-players-store", "data")],
        [State("start-game-button", "n_clicks")]
    )
    def update_start_button(opponent_name, selected_players, n_clicks):
        """Aktualisiert Start-Button State"""
        has_opponent = opponent_name and opponent_name.strip()
        has_players = selected_players and len(selected_players) > 0
        
        disabled = not (has_opponent and has_players)
        
        return disabled, None
    
    
    @app.callback(
        Output("url", "pathname"),
        [Input("start-game-button", "n_clicks")],
        [State("opponent-name-input", "value"),
         State("selected-players-store", "data")]
    )
    def create_game(n_clicks, opponent_name, selected_players):
        """Erstellt Spiel und navigiert zu Game-Play"""
        if not n_clicks or not opponent_name or not selected_players:
            return no_update
        
        try:
            # Konvertiere selected_players in GamePlayerAssignment-Format
            players = []
            for player_id, line_number in selected_players.items():
                players.append({
                    "player_id": int(player_id),
                    "line_number": line_number
                })
            
            game_data = {
                "opponent_name": opponent_name,
                "game_date": datetime.utcnow().isoformat() + "Z",
                "players": players
            }
            
            game = api_client.create_game(game_data)
            
            # Navigiere zu Game-Play und setze game_id
            return f"/play?game_id={game['id']}"
        
        except Exception as e:
            print(f"Fehler beim Erstellen des Spiels: {e}")
            return no_update
