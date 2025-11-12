"""
Callbacks für Spiel-Management
"""
from dash import Input, Output, State, callback_context, html, dcc
from dash.dependencies import ALL, MATCH
from dash import no_update
import dash_bootstrap_components as dbc
from services.api_client import api_client
from datetime import datetime
from layout.game_setup_layout import create_player_selection_card


def load_last_game_assignments():
    """Lädt die Linienzuordnung aus dem letzten Spiel"""
    try:
        # Hole alle Spiele, sortiert nach Datum (neuestes zuerst)
        games = api_client.get_games()
        if not games:
            return {}
        
        # Sortiere nach game_date (neuestes zuerst)
        games_sorted = sorted(games, key=lambda x: x.get("game_date", ""), reverse=True)
        
        # Nimm das neueste Spiel
        last_game = games_sorted[0]
        game_id = last_game.get("id")
        
        if not game_id:
            return {}
        
        # Hole Spieler-Zuordnungen des letzten Spiels
        game_players = api_client.get_game_players(game_id)
        
        # Erstelle Dictionary: player_id -> line_number
        assignments = {}
        for gp in game_players:
            player_id = gp.get("player_id")
            line_number = gp.get("line_number")
            if player_id is not None:
                assignments[player_id] = line_number
        
        return assignments
    except Exception as e:
        print(f"DEBUG: Fehler beim Laden der letzten Zuordnung: {e}")
        return {}


def register_game_callbacks(app):
    """Registriert Game-Callbacks"""
    
    @app.callback(
        Output("players-store", "data"),
        [Input("url", "pathname")],
        prevent_initial_call=False
    )
    def load_players(pathname):
        """Lädt Spieler-Liste beim Seitenaufruf"""
        print(f"DEBUG: load_players aufgerufen mit pathname: {pathname}")
        
        # Nur auf Setup-Seite laden
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        if _p not in ("/", "/setup"):
            return no_update
        
        try:
            players = api_client.get_players()
            if not players:
                return []
            return players
        except Exception as e:
            print(f"DEBUG ERROR: Fehler beim Laden der Spieler: {e}")
            return []
    
    @app.callback(
        Output("selected-players-store", "data", allow_duplicate=True),
        [Input("players-store", "data"),
         Input("url", "pathname")],
        [State("selected-players-store", "data")],
        prevent_initial_call=True
    )
    def load_last_assignments_on_setup(players, pathname, current_selected):
        """Lädt letzte Zuordnung beim Öffnen der Setup-Seite"""
        ctx = callback_context
        
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        if _p not in ("/", "/setup"):
            return no_update
        
        # Prüfe ob wir durch URL-Wechsel getriggert wurden (zurück zur Setup-Seite)
        trigger_id = ctx.triggered[0]["prop_id"] if ctx.triggered else ""
        is_url_trigger = "url" in trigger_id
        
        # Wenn wir durch URL-Wechsel zur Setup-Seite kommen, lade immer die neueste Zuordnung
        if is_url_trigger:
            try:
                last_assignments = load_last_game_assignments()
                if last_assignments:
                    print(f"DEBUG: Letzte Zuordnung nach URL-Wechsel geladen: {last_assignments}")
                    return last_assignments
            except Exception as e:
                print(f"DEBUG: Fehler beim Laden der letzten Zuordnung: {e}")
            return no_update
        
        # Wenn bereits Werte vorhanden sind und wir nicht durch URL-Wechsel getriggert wurden, nicht überschreiben
        if current_selected and not is_url_trigger:
            return no_update
        
        # Wenn keine Spieler vorhanden sind, nichts tun
        if not players or len(players) == 0:
            return no_update
        
        # Lade letzte Zuordnung beim ersten Öffnen der Seite
        try:
            last_assignments = load_last_game_assignments()
            if last_assignments:
                print(f"DEBUG: Letzte Zuordnung geladen: {last_assignments}")
                return last_assignments
        except Exception as e:
            print(f"DEBUG: Fehler beim Laden der letzten Zuordnung: {e}")
        
        return no_update
    
    @app.callback(
        Output("selected-players-store", "data"),
        [Input({"type": "player-line-dropdown", "index": ALL}, "value")],
        [State({"type": "player-line-dropdown", "index": ALL}, "id"),
         State("selected-players-store", "data"),
         State("url", "pathname"),
         State("players-store", "data")],
        prevent_initial_call=False
    )
    def update_selected_players(dropdown_values, dropdown_ids, current_selected, pathname, players):
        """Aktualisiert selected-players-store basierend auf Dropdown-Änderungen"""
        ctx = callback_context
        
        # Nur auf Setup-Seite ausführen
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        if _p not in ("/", "/setup"):
            return current_selected or {}
        
        selected_players = current_selected.copy() if current_selected else {}
        NOT_SELECTED = -999
        
        # Wenn Dropdowns vorhanden sind, aktualisiere alle Werte
        if dropdown_values and dropdown_ids:
            for i, dd_id in enumerate(dropdown_ids):
                player_id = dd_id.get("index")
                if player_id is not None and i < len(dropdown_values):
                    dropdown_value = dropdown_values[i]
                    if dropdown_value is not None and dropdown_value != NOT_SELECTED:
                        selected_players[player_id] = dropdown_value
                    else:
                        # Entferne Spieler, wenn NOT_SELECTED gewählt wurde
                        if player_id in selected_players:
                            selected_players.pop(player_id, None)
        
        # Wenn keine Dropdown-Werte vorhanden sind, aber wir initial laden, lade letzte Zuordnung
        # ODER wenn Dropdowns vorhanden sind, aber selected_players leer ist (z.B. beim ersten Laden mit bereits gesetzten Dropdown-Werten)
        if (not ctx.triggered and not selected_players) or (dropdown_values and dropdown_ids and not selected_players):
            try:
                last_assignments = load_last_game_assignments()
                if last_assignments:
                    print(f"DEBUG: update_selected_players: Letzte Zuordnung geladen: {last_assignments}")
                    selected_players = last_assignments.copy()
            except Exception as e:
                print(f"DEBUG: Fehler beim Laden der letzten Zuordnung: {e}")
        
        # WICHTIG: Wenn Dropdowns vorhanden sind, aber selected_players nicht mit den Dropdown-Werten übereinstimmt,
        # aktualisiere selected_players basierend auf den aktuellen Dropdown-Werten
        if dropdown_values and dropdown_ids:
            # Erstelle temporäres Dictionary aus Dropdown-Werten
            temp_selected = {}
            for i, dd_id in enumerate(dropdown_ids):
                player_id = dd_id.get("index")
                if player_id is not None and i < len(dropdown_values):
                    dropdown_value = dropdown_values[i]
                    if dropdown_value is not None and dropdown_value != NOT_SELECTED:
                        temp_selected[player_id] = dropdown_value
            
            # Wenn temp_selected Werte hat, aber selected_players leer ist oder nicht übereinstimmt,
            # verwende temp_selected
            if temp_selected and (not selected_players or selected_players != temp_selected):
                print(f"DEBUG: update_selected_players: Synchronisiere mit Dropdown-Werten: {temp_selected}")
                selected_players = temp_selected
        
        print(f"DEBUG: update_selected_players: {len(selected_players)} ausgewählte Spieler: {selected_players}")
        return selected_players
    
    @app.callback(
        Output("player-selection-container", "children", allow_duplicate=True),
        [Input("players-store", "data"),
         Input({"type": "player-line-dropdown", "index": ALL}, "value"),
         Input("url", "pathname"),
         Input("selected-players-store", "data")],
        [State({"type": "player-line-dropdown", "index": ALL}, "id")],
        prevent_initial_call='initial_duplicate'
    )
    def update_player_cards(players, dropdown_values, pathname, selected_players_store, dropdown_ids):
        """Erstellt/aktualisiert Spieler-Karten basierend auf aktuellen Dropdown-Werten"""
        ctx = callback_context
        
        # Nur auf Setup-Seite ausführen
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        if _p not in ("/", "/setup"):
            return no_update
        
        # Wenn players-store noch leer ist, return no_update
        if not players or len(players) == 0:
            return no_update
        
        # Erstelle Dictionary aus aktuellen Dropdown-Werten
        current_selections = {}
        NOT_SELECTED = -999
        
        if dropdown_values and dropdown_ids:
            for i, dd_id in enumerate(dropdown_ids):
                player_id = dd_id.get("index")
                if player_id is not None and i < len(dropdown_values):
                    dropdown_value = dropdown_values[i]
                    if dropdown_value is not None and dropdown_value != NOT_SELECTED:
                        current_selections[player_id] = dropdown_value
        
        # Wenn keine Dropdown-Werte vorhanden sind, verwende selected-players-store oder lade letzte Zuordnung
        trigger_id = ctx.triggered[0]["prop_id"] if ctx.triggered else ""
        if not current_selections:
            # Versuche zuerst selected-players-store zu verwenden
            if selected_players_store:
                print(f"DEBUG: update_player_cards: Verwende selected-players-store: {selected_players_store}")
                current_selections = selected_players_store.copy()
            elif "player-line-dropdown" not in trigger_id:
                # Wenn auch selected-players-store leer ist, lade letzte Zuordnung
                try:
                    last_assignments = load_last_game_assignments()
                    if last_assignments:
                        print(f"DEBUG: update_player_cards: Letzte Zuordnung geladen: {last_assignments}")
                        current_selections = last_assignments.copy()
                except Exception as e:
                    print(f"DEBUG: Fehler beim Laden der letzten Zuordnung: {e}")
        
        # Erstelle Karten für alle Spieler
        player_cards = []
        for player in players:
            player_id = player["id"]
            selected_line = current_selections.get(player_id) if current_selections else None
            
            # Stelle sicher, dass role ein String ist
            role_value = player.get("role", "field_player")
            if not isinstance(role_value, str):
                if hasattr(role_value, "value"):
                    role_value = role_value.value
                elif hasattr(role_value, "name"):
                    role_value = role_value.name.lower()
                else:
                    role_value = str(role_value)
            
            print(f"DEBUG: update_player_cards: Player {player_id} - selected_line={selected_line}")
            
            card = create_player_selection_card(
                player_id=player_id,
                player_name=player["name"],
                role=role_value,
                selected_line=selected_line
            )
            player_cards.append(card)
        
        print(f"DEBUG: update_player_cards: {len(player_cards)} Spieler-Karten erstellt")
        return player_cards
    
    @app.callback(
        [Output("start-game-button", "disabled"),
         Output("game-id-store", "data")],
        [Input("url", "pathname"),
         Input("selected-players-store", "data")],
        [State("opponent-name-input", "value"),
         State("game-date-input", "value"),
         State("start-game-button", "n_clicks")],
        prevent_initial_call=False
    )
    def update_start_button(pathname, selected_players, opponent_name, game_date, n_clicks):
        """Aktualisiert Start-Button State"""
        # Prüfe zuerst die Seite, bevor auf Inputs zugegriffen wird
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        
        # Wenn wir nicht auf der Setup-Seite sind, gib Standardwerte zurück
        if _p not in ("/", "/setup"):
            return no_update, no_update
        
        # Nur wenn wir auf der Setup-Seite sind, können wir die Inputs verwenden
        # Wenn die Inputs None sind (Element existiert nicht), behandeln wir sie als nicht vorhanden
        has_opponent = opponent_name and opponent_name.strip() if opponent_name else False
        has_date = game_date and game_date.strip() if game_date else False
        has_players = selected_players and len(selected_players) > 0
        
        disabled = not (has_opponent and has_date and has_players)
        return disabled, None
    
    @app.callback(
        [Output("url", "pathname", allow_duplicate=True),
         Output("game-id-store", "data", allow_duplicate=True)],
        [Input("start-game-button", "n_clicks")],
        [State("opponent-name-input", "value"),
         State("game-date-input", "value"),
         State("selected-players-store", "data"),
         State("url", "pathname")],
        prevent_initial_call=True
    )
    def create_game(n_clicks, opponent_name, game_date, selected_players, pathname):
        """Erstellt Spiel und navigiert zu Game-Play"""
        ctx = callback_context
        
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        if _p not in ("/", "/setup"):
            return no_update, no_update
        
        if not ctx.triggered:
            return no_update, no_update
        
        trigger_id = ctx.triggered[0]["prop_id"]
        if "start-game-button" not in trigger_id or not n_clicks:
            return no_update, no_update
        
        if not opponent_name or not opponent_name.strip():
            return no_update, no_update
        
        if not game_date or not game_date.strip():
            return no_update, no_update
        
        if not selected_players or len(selected_players) == 0:
            return no_update, no_update
        
        try:
            # Konvertiere selected_players in GamePlayerAssignment-Format
            players = []
            for player_id, line_number in selected_players.items():
                players.append({
                    "player_id": int(player_id),
                    "line_number": line_number
                })
            
            # Konvertiere Datum von YYYY-MM-DD zu ISO-Format
            if game_date:
                from datetime import datetime as dt
                date_obj = dt.strptime(game_date, "%Y-%m-%d")
                game_date_iso = date_obj.replace(hour=12, minute=0, second=0).isoformat() + "Z"
            else:
                game_date_iso = datetime.utcnow().isoformat() + "Z"
            
            game_data = {
                "opponent_name": opponent_name.strip(),
                "game_date": game_date_iso,
                "players": players
            }
            
            print(f"DEBUG: Erstelle Spiel mit Daten: {game_data}")
            game = api_client.create_game(game_data)
            game_id = game.get("id")
            
            # Navigiere zu Game-Play und setze game_id
            return f"/play?game_id={game_id}", game_id
        
        except Exception as e:
            import traceback
            print(f"DEBUG ERROR: Fehler beim Erstellen des Spiels: {e}\n{traceback.format_exc()}")
            return no_update, no_update
    
    @app.callback(
        [Output("delete-game-dropdown", "options"),
         Output("delete-game-dropdown", "value")],
        [Input("url", "pathname"),
         Input("delete-game-button", "n_clicks")],
        prevent_initial_call=False
    )
    def load_games_for_deletion(pathname, delete_clicks):
        """Lädt alle Spiele für Delete-Dropdown"""
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        if _p not in ("/", "/setup"):
            return [], None
        
        try:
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
    
    @app.callback(
        Output("delete-game-button", "disabled"),
        [Input("delete-game-dropdown", "value")],
        [State("url", "pathname")]
    )
    def update_delete_button(game_id, pathname):
        """Aktualisiert Delete-Button State"""
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        if _p not in ("/", "/setup"):
            return True
        
        return not game_id
    
    @app.callback(
        [Output("delete-game-dropdown", "value", allow_duplicate=True),
         Output("delete-game-dropdown", "options", allow_duplicate=True)],
        [Input("delete-game-button", "n_clicks")],
        [State("delete-game-dropdown", "value"),
         State("url", "pathname")],
        prevent_initial_call=True
    )
    def delete_game(n_clicks, game_id, pathname):
        """Löscht ein Spiel"""
        ctx = callback_context
        
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        if _p not in ("/", "/setup"):
            return no_update, no_update
        
        if not ctx.triggered or not n_clicks or not game_id:
            return no_update, no_update
        
        try:
            api_client.delete_game(game_id)
            print(f"DEBUG: Spiel {game_id} gelöscht")
            
            # Lade Spiele neu
            games = api_client.get_games()
            options = []
            for game in games:
                opponent = game.get("opponent_name", "Unbekannt")
                game_date = game.get("game_date", "")
                g_id = game.get("id")
                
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
                options.append({"label": label, "value": g_id})
            
            return None, options
        except Exception as e:
            print(f"Fehler beim Löschen des Spiels: {e}")
            import traceback
            traceback.print_exc()
            return no_update, no_update
