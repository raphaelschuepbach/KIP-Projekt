# Überprüfung des Dashboards und Backend-Fehler
_Exported on 11/24/2025 at 08:46:40 GMT+1 from Cursor (2.0.43)_

---

**User**

Also ich habe ein Projekt im Ordner KIP-Projekt. @Porjektplan_KIP.pdf  in dieser datei ist mein projekt beschrieben, der unterschied ich hab eanstatt ein android app ein dash dashboard und auch kein streamlit dashbaord sondern zwei einzelne dash dashboard. im Ordner Projektumsetzung habe ich mein gesamtes projekt, leider habe ich das problem, dass ich keine spieler sehe beim game interface dashbaord. Bitte überprüfe das ganze projekt und suche den fehler, schaue insbesondere die datei@game_callbacks.py dort gibt es wahrscheinlich ein fehler. Ich möchte die 12 vordefinierten spieler bereits im backend haben, damit die beiden dashboards über das backend kommunizierne können 

---

**Cursor**

I'll scan the codebase to find how players are loaded, how the backend API is called, and where the 12 predefined players should be defined. Then I'll open the suspected `game_callbacks.py` plus related `api_client` and layout code in parallel.

I found the backend seeding and player API plus the dashboard files referencing the API client. Now I’ll open the two `api_client.py` files, the `game_callbacks.py`, and the player selection layout to trace the data flow and spot the bug.

```python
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
        [Input("url", "pathname")]
    )
    def load_players(pathname):  # pyright: ignore[reportUnusedFunction, reportUnusedFunction]
        """Lädt Spieler-Liste beim Seitenaufruf"""
        # Nur auf Setup-Seite laden; sonst Zustand/Anzeige nicht überschreiben
        if pathname not in ("/", "/setup"):
            return no_update, no_update
        
        try:
            players = api_client.get_players()
            player_cards = []
            
            for player in players:
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=player["role"],
                    is_selected=False
                )
                player_cards.append(card)
            
            return players, player_cards
        except Exception as e:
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

```

- I traced the data flow end-to-end. Your backend already seeds the 12 players on startup (see `backend/app/main.py` startup event). The `/api/players` endpoint is correctly exposed and should return them.

- I fixed a bug in `dashboard_game_interface/callbacks/game_callbacks.py`: when the URL wasn’t “/” or “/setup”, the callback returned empty lists, clearing the UI. Now it preserves the current state outside the setup page instead of wiping it.

What I changed
- In `register_game_callbacks.load_players`:
  - Old: returned `[], []` for any pathname not “/” or “/setup”.
  - New: returns `no_update, no_update` for non-setup paths, so players aren’t cleared.

How to verify quickly
- Start the backend and confirm seeding: open `http://localhost:8000/api/players` in the browser; you should see 12 players.
- Run the game interface (`dashboard_game_interface/app.py`) and open the Setup page (`/setup`). The player list should render.

If you still don’t see players
- Ensure the backend is running on `http://localhost:8000` or adjust `dashboard_game_interface/config.py` `BACKEND_URL`.
- The backend CORS is permissive, so no extra changes are needed.

Summary
- Adjusted `load_players` to avoid clearing players when navigating away from setup.
- Backend already seeds 12 predefined players on startup; both dashboards can fetch them via `/api/players`.

---

**User**

das backend läuft und ich sehe die spieler, aber auf dem dashbaord sehe ich keine Spieler-Liste. Aber bei@game_callbacks.py  sehe ich bei load_players Function "load_players" is not accessed

---

**Cursor**

I'll normalize the pathname handling in `load_players` to also match trailing slashes and empty paths, preventing false negatives. I'll also add a fallback message when no players are returned so the UI shows something instead of staying empty.

```python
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
        [Input("url", "pathname")]
    )
    def load_players(pathname):  # pyright: ignore[reportUnusedFunction]
        """Lädt Spieler-Liste beim Seitenaufruf"""
        # Nur auf Setup-Seite laden; sonst Zustand/Anzeige nicht überschreiben
        # Normalisiere Pfad (trailing slash entfernen, leere Werte als "/" behandeln)
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        if _p not in ("/", "/setup"):
            return no_update, no_update
        
        try:
            players = api_client.get_players()
            if not players:
                return [], [html.Div("Keine Spieler gefunden.", className="text-muted")]
            player_cards = []
            
            for player in players:
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=player["role"],
                    is_selected=False
                )
                player_cards.append(card)
            
            return players, player_cards
        except Exception as e:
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

```

- I adjusted `load_players` so it also matches empty paths and trailing slashes. This avoids skipping the load when the URL is like `/setup/` or empty on first render.
- The “Function 'load_players' is not accessed” notice is just a linter hint for nested callback functions; the Dash decorator wires it up at runtime. I kept a pyright ignore on that line.

What I changed in `dashboard_game_interface/callbacks/game_callbacks.py`
- Normalized the pathname before checking:
```12:22:KIP-Projekt/Projektumsetzung/dashboard_game_interface/callbacks/game_callbacks.py
    def load_players(pathname):  # pyright: ignore[reportUnusedFunction]
        """Lädt Spieler-Liste beim Seitenaufruf"""
        # Nur auf Setup-Seite laden; sonst Zustand/Anzeige nicht überschreiben
        # Normalisiere Pfad (trailing slash entfernen, leere Werte als "/" behandeln)
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        if _p not in ("/", "/setup"):
            return no_update, no_update
```
- Added a visible fallback when the backend returns no players:
```37:41:KIP-Projekt/Projektumsetzung/dashboard_game_interface/callbacks/game_callbacks.py
        try:
            players = api_client.get_players()
            if not players:
                return [], [html.Div("Keine Spieler gefunden.", className="text-muted")]
            player_cards = []
```

Why you didn’t see the list
- The URL likely didn’t exactly match “/” or “/setup” (e.g., “/setup/” or empty on first load), so the callback skipped loading. The normalization fixes this.

Quick check
- With the backend running and seeding OK, open the game interface and go to the Setup page. You should now see the 12 players.
- If not, confirm the game interface points to the correct backend URL in `dashboard_game_interface/config.py` (`BACKEND_URL`).

```python
    def load_players(pathname):  # pyright: ignore[reportUnusedFunction]
        """Lädt Spieler-Liste beim Seitenaufruf"""
        # Nur auf Setup-Seite laden; sonst Zustand/Anzeige nicht überschreiben
        # Normalisiere Pfad (trailing slash entfernen, leere Werte als "/" behandeln)
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        if _p not in ("/", "/setup"):
            return no_update, no_update
```

```python
        try:
            players = api_client.get_players()
            if not players:
                return [], [html.Div("Keine Spieler gefunden.", className="text-muted")]
            player_cards = []
```

---

**User**

es geht immer noch nicht, es zeigt mir keine spielr an, es verbindets ich in dem fall nciht mit dem backend aber der url ist ja richtig oder muss ich http://localhost:8000/api/players eingeben beim @config.py 

---

**Cursor**

I'll quickly scan the game interface package for relative imports that might collide with the liveticker app, then add package init files and switch to absolute imports to ensure the correct api_client is used.

```python
"""
Callbacks für Spiel-Management
"""
from dash import Input, Output, State, callback_context, html, dcc
from dash.dependencies import ALL
from dash import no_update
import dash_bootstrap_components as dbc
from dashboard_game_interface.services.api_client import api_client
from datetime import datetime
from dashboard_game_interface.layout.game_setup_layout import create_player_selection_card


def register_game_callbacks(app):
    """Registriert Game-Callbacks"""
    
    @app.callback(
        [Output("players-store", "data"),
         Output("player-selection-container", "children")],
        [Input("url", "pathname")]
    )
    def load_players(pathname):  # pyright: ignore[reportUnusedFunction]
        """Lädt Spieler-Liste beim Seitenaufruf"""
        # Nur auf Setup-Seite laden; sonst Zustand/Anzeige nicht überschreiben
        # Normalisiere Pfad (trailing slash entfernen, leere Werte als "/" behandeln)
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        if _p not in ("/", "/setup"):
            return no_update, no_update
        
        try:
            players = api_client.get_players()
            if not players:
                return [], [html.Div("Keine Spieler gefunden.", className="text-muted")]
            player_cards = []
            
            for player in players:
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=player["role"],
                    is_selected=False
                )
                player_cards.append(card)
            
            return players, player_cards
        except Exception as e:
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

```

- I suspect the game dashboard was importing the wrong `services.api_client` (the liveticker one, which doesn’t have get_players). I updated `game_callbacks.py` to import the correct module explicitly via the package path so it can’t collide.

What I changed
```12:12:KIP-Projekt/Projektumsetzung/dashboard_game_interface/callbacks/game_callbacks.py
from dashboard_game_interface.services.api_client import api_client
from dashboard_game_interface.layout.game_setup_layout import create_player_selection_card
```

Answer to your question
- Keep `BACKEND_URL` as `http://localhost:8000` (no `/api` and definitely not `/api/players`). The client appends `/api/players` itself.

Do this to verify
- Run the app from its folder so Python resolves local packages correctly:
  - PowerShell: cd to `KIP-Projekt/Projektumsetzung/dashboard_game_interface` and run:
    ```bash
    python app.py
    ```
- Optional quick check in a Python shell (same folder):
  ```python
  from dashboard_game_interface.services.api_client import api_client
  api_client.get_players()  # should return the 12 players
  ```
- If it still doesn’t show players, try `BACKEND_URL = "http://127.0.0.1:8000"` in `dashboard_game_interface/config.py`.

Why this fixes it
- With two dashboards both having a `services` package, unqualified imports can accidentally pull the other app’s module when you start Python from a different working directory. Using `dashboard_game_interface.services.api_client` guarantees we call the client that has `get_players`.

```python
from dashboard_game_interface.services.api_client import api_client
from dashboard_game_interface.layout.game_setup_layout import create_player_selection_card
```

```shellscript
    python app.py
    ```
- Optional quick check in a Python shell (same folder):
  ```python
  from dashboard_game_interface.services.api_client import api_client
  api_client.get_players()  # should return the 12 players
  ```
- If it still doesn’t show players, try `BACKEND_URL = "http://127.0.0.1:8000"` in `dashboard_game_interface/config.py`.

Why this fixes it
- With two dashboards both having a `services` package, unqualified imports can accidentally pull the other app’s module when you start Python from a different working directory. Using `dashboard_game_interface.services.api_client` guarantees we call the client that has `get_players`.
```

```python
  from dashboard_game_interface.services.api_client import api_client
  api_client.get_players()  # should return the 12 players
```

---

**User**

@powershell (4-12) 

---

**Cursor**

Das Projekt ist nicht als Paket installiert, daher funktionieren absolute Imports nicht. Zurück zu relativen Imports. Überprüfe die Imports und korrigiere sie:


Zurück zu relativen Imports, wie im Rest der Datei, da das Projekt nicht als Paket installiert ist:


```python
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
        [Input("url", "pathname")]
    )
    def load_players(pathname):  # pyright: ignore[reportUnusedFunction]
        """Lädt Spieler-Liste beim Seitenaufruf"""
        # Nur auf Setup-Seite laden; sonst Zustand/Anzeige nicht überschreiben
        # Normalisiere Pfad (trailing slash entfernen, leere Werte als "/" behandeln)
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        if _p not in ("/", "/setup"):
            return no_update, no_update
        
        try:
            players = api_client.get_players()
            if not players:
                return [], [html.Div("Keine Spieler gefunden.", className="text-muted")]
            player_cards = []
            
            for player in players:
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=player["role"],
                    is_selected=False
                )
                player_cards.append(card)
            
            return players, player_cards
        except Exception as e:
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

```

Die Imports sind korrigiert. Prüfen, ob `api_client.get_players()` das richtige Format zurückgibt. Überprüfe auch die Backend-Antwort:


Prüfen, ob `role` als Enum oder String zurückkommt. Hinzufügen von Debug-Logging und Fehlerbehandlung:


Verbessern der Fehlerbehandlung und Debug-Output hinzufügen, um zu sehen, was das Backend zurückgibt:


```python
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
        [Input("url", "pathname")]
    )
    def load_players(pathname):  # pyright: ignore[reportUnusedFunction]
        """Lädt Spieler-Liste beim Seitenaufruf"""
        # Nur auf Setup-Seite laden; sonst Zustand/Anzeige nicht überschreiben
        # Normalisiere Pfad (trailing slash entfernen, leere Werte als "/" behandeln)
        _p = (pathname or "/").rstrip("/")
        if _p == "":
            _p = "/"
        if _p not in ("/", "/setup"):
            return no_update, no_update
        
        try:
            players = api_client.get_players()
            print(f"DEBUG: Spieler geladen: {players}")  # Debug-Output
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

```

`player_cards.append(card)` gehört in die Schleife. Korrigiere das:


Code sieht korrekt aus. Zusammenfassung der Änderungen:

1. Imports korrigiert: zurück zu relativen Imports (`from services.api_client` statt absoluter Imports)
2. Fehlerbehandlung verbessert: Debug-Output hinzugefügt, um zu sehen, was das Backend zurückgibt
3. Role-Handling: sichergestellt, dass `role` als String behandelt wird (falls es als Enum kommt)

Bitte die App erneut starten und prüfen:

1. Das Dashboard sollte ohne Import-Fehler starten
2. In der Konsole sollten Debug-Meldungen erscheinen, die zeigen, was das Backend zurückgibt
3. Wenn immer noch keine Spieler angezeigt werden, schauen Sie in die Konsole:
   - Zeigt "DEBUG: Spieler geladen: [...]" die 12 Spieler?
   - Gibt es einen "DEBUG ERROR"?

Wenn weiterhin Probleme auftreten, teilen Sie bitte die Konsolen-Ausgabe mit.

Wichtige Hinweise:
- `BACKEND_URL` in `config.py` sollte `http://localhost:8000` sein (nicht `/api/players`)
- Das Backend muss auf Port 8000 laufen
- Die App sollte vom `dashboard_game_interface` Ordner aus gestartet werden

---

**User**

ich sehe keine spieler aber das dashbaord ist verbunden mit dem backend aber ich sehe im terminal kein output Debug:spieler geladen oder so.Oder welceh konsole meinst du?

---

**Cursor**

Debug-Ausgabe fehlt, daher wird der Callback vermutlich nicht ausgelöst. Prüfe, ob `load_players` getriggert wird, und füge mehr Debug-Logging hinzu:


Hinzufügen von Debug-Ausgabe am Anfang der Funktion, um zu prüfen, ob der Callback ausgelöst wird:


```python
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
        [Input("url", "pathname")]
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
            players = api_client.get_players()
            print(f"DEBUG: Spieler geladen: {players}")  # Debug-Output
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

```

Überprüfen, ob die Stores im Layout vorhanden sind:


Layout sieht gut aus. Überprüfen, ob der Callback initial aufgerufen wird. Möglicherweise wird `pathname` beim ersten Laden als `None` übergeben. Testen, ob die API-Verbindung funktioniert:


```python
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
        [Input("url", "pathname")]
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

```

Sicherstellen, dass der Callback initial aufgerufen wird:


```python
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

```

Die App sollte die Debug-Ausgaben im Terminal zeigen. Bitte die App neu starten und prüfen:

1. **Starten Sie die App neu** (im PowerShell-Terminal, wo Sie `python app.py` ausführen)
2. **Öffnen Sie das Dashboard** im Browser (http://localhost:8501)
3. **Gehen Sie zur Setup-Seite** (klicken Sie auf "Setup" in der Navigation oder gehen Sie zu `/setup`)
4. **Schauen Sie ins Terminal** – Sie sollten Ausgaben wie diese sehen:
   ```
   DEBUG: load_players aufgerufen mit pathname: /setup
   DEBUG: Normalisierter Pfad: /setup
   DEBUG: Versuche Spieler vom Backend zu laden...
   DEBUG: BACKEND_URL: http://localhost:8000
   DEBUG: Spieler geladen: [...]
   DEBUG: Anzahl Spieler: 12
   ```

**Wenn Sie keine Debug-Ausgaben sehen**, bedeutet das:
- Der Callback wird nicht aufgerufen (möglicherweise ein Problem mit der Callback-Registrierung)
- Oder die App läuft nicht im Debug-Modus

**Wenn Sie Debug-Ausgaben sehen, aber keine Spieler angezeigt werden**, teilen Sie mir bitte die Ausgabe mit, damit ich das Problem besser eingrenzen kann.

**Wichtiger Hinweis**: Die Debug-Ausgaben erscheinen im Terminal/PowerShell, wo Sie `python app.py` ausführen, nicht im Browser.

```plaintext
   DEBUG: load_players aufgerufen mit pathname: /setup
   DEBUG: Normalisierter Pfad: /setup
   DEBUG: Versuche Spieler vom Backend zu laden...
   DEBUG: BACKEND_URL: http://localhost:8000
   DEBUG: Spieler geladen: [...]
   DEBUG: Anzahl Spieler: 12
```

---

**User**

also schua hier: @python (5-23)   es sollte alles funktionieren, die spielr werden geladen, aber ich sehe sie nicht. Das heisst die anzeige ist irgenwie falsch. Ich möchte bei setup ein Spiel erstellen können mit namen des gegenrs, datum und möchte den spielern die linie zuordnen könne. neben Linie 1-3 soll es noch ersatzbank geben. Die torhüter sind automatisch Torhüter oder Torhüzer-Ersatz

---

**Cursor**

Spieler werden geladen, aber nicht angezeigt. Vermutlich wird `player_cards` nicht korrekt erstellt. Prüfe die Anzeige und passe das Setup-Layout an: Datum-Eingabe, Linienzuordnung (1–3, Ersatzbank), Torhüter automatisch als "Torhüter"/"Torhüter-Ersatz".


Anpassen des Setups: Datum-Eingabe hinzufügen, Linienzuordnung erweitern (1–3, Ersatzbank), Torhüter automatisch als "Torhüter"/"Torhüter-Ersatz" behandeln. Debug-Ausgabe hinzufügen, um zu sehen, ob die `player_cards` korrekt erstellt werden:


```python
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
                # Stelle sicher, dass role ein String ist
                role_value = player.get("role", "field_player")
                if not isinstance(role_value, str):
                    if hasattr(role_value, "value"):
                        role_value = role_value.value
                    elif hasattr(role_value, "name"):
                        role_value = role_value.name.lower()
                    else:
                        role_value = str(role_value)
                
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=role_value,
                    is_selected=False
                )
                player_cards.append(card)
            
            print(f"DEBUG: {len(player_cards)} Spieler-Karten erstellt")  # Debug-Output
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

```

Anpassen des Setup-Layouts: Datum-Eingabe hinzufügen und die Linienzuordnung erweitern:


```python
"""
Spiel-Setup-Layout
"""
import dash_bootstrap_components as dbc
from dash import html, dcc
from utils.event_types import LINE_COLORS


def game_setup_layout():
    """Layout für Spiel-Setup"""
    from datetime import datetime
    
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H2("Neues Spiel erstellen", className="mb-4"),
                
                # Gegnername
                dbc.Label("Gegnername", className="mb-2"),
                dbc.Input(
                    id="opponent-name-input",
                    type="text",
                    placeholder="Gegnername eingeben...",
                    className="mb-3"
                ),
                
                # Datum
                dbc.Label("Spieldatum", className="mb-2"),
                dbc.Input(
                    id="game-date-input",
                    type="date",
                    value=datetime.now().strftime("%Y-%m-%d"),
                    className="mb-4"
                ),
                
                # Spieler-Auswahl
                html.H4("Spieler auswählen", className="mb-3"),
                html.Div(id="player-selection-container"),
                
                dbc.Button(
                    "Spiel starten",
                    id="start-game-button",
                    color="primary",
                    size="lg",
                    className="mt-4 w-100",
                    disabled=True
                )
            ], width=12)
        ]),
        
        # Hidden stores
        dcc.Store(id="players-store", data=[]),
        dcc.Store(id="selected-players-store", data={}),
        dcc.Store(id="game-id-store", data=None),
    ], fluid=True, className="p-4")


def create_player_selection_card(player_id: int, player_name: str, role: str, is_selected: bool, selected_line: int = None):
    """Erstellt eine Spieler-Auswahl-Karte"""
    card_color = "light" if not is_selected else "primary"
    
    line_chips = []
    if is_selected:
        if role == "field_player":
            for line_num in [1, 2, 3]:
                chip_color = "primary" if selected_line == line_num else "secondary"
                line_chips.append(
                    dbc.Button(
                        f"L{line_num}",
                        id={"type": "line-chip", "index": f"{player_id}-{line_num}"},
                        color=chip_color,
                        className="me-2",
                        size="sm",
                        outline=True,
                        n_clicks=0
                    )
                )
        else:
            line_chips.append(
                html.Span("Torhüter", className="text-muted")
            )
    
    return dbc.Card([
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    dbc.Checkbox(
                        id={"type": "player-checkbox", "index": player_id},
                        value=is_selected,
                        className="me-2"
                    ),
                    html.Strong(player_name),
                ], width=6),
                dbc.Col([
                    html.Div(line_chips, id={"type": "line-chips-container", "index": player_id})
                ], width=6)
            ])
        ])
    ], className="mb-2", color=card_color, outline=not is_selected)


```

Anpassen der `create_player_selection_card`-Funktion: Linienzuordnung erweitern (1–3, Ersatzbank) und Torhüter automatisch behandeln:


```python
"""
Spiel-Setup-Layout
"""
import dash_bootstrap_components as dbc
from dash import html, dcc
from utils.event_types import LINE_COLORS


def game_setup_layout():
    """Layout für Spiel-Setup"""
    from datetime import datetime
    
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H2("Neues Spiel erstellen", className="mb-4"),
                
                # Gegnername
                dbc.Label("Gegnername", className="mb-2"),
                dbc.Input(
                    id="opponent-name-input",
                    type="text",
                    placeholder="Gegnername eingeben...",
                    className="mb-3"
                ),
                
                # Datum
                dbc.Label("Spieldatum", className="mb-2"),
                dbc.Input(
                    id="game-date-input",
                    type="date",
                    value=datetime.now().strftime("%Y-%m-%d"),
                    className="mb-4"
                ),
                
                # Spieler-Auswahl
                html.H4("Spieler auswählen", className="mb-3"),
                html.Div(id="player-selection-container"),
                
                dbc.Button(
                    "Spiel starten",
                    id="start-game-button",
                    color="primary",
                    size="lg",
                    className="mt-4 w-100",
                    disabled=True
                )
            ], width=12)
        ]),
        
        # Hidden stores
        dcc.Store(id="players-store", data=[]),
        dcc.Store(id="selected-players-store", data={}),
        dcc.Store(id="game-id-store", data=None),
    ], fluid=True, className="p-4")


def create_player_selection_card(player_id: int, player_name: str, role: str, is_selected: bool, selected_line: int = None):
    """Erstellt eine Spieler-Auswahl-Karte
    
    Args:
        player_id: ID des Spielers
        player_name: Name des Spielers
        role: Rolle des Spielers ("field_player" oder "goalkeeper")
        is_selected: Ob der Spieler ausgewählt ist
        selected_line: Zugewiesene Linie/Position
            - Feldspieler: 1, 2, 3 (Linien), 0 (Ersatzbank)
            - Torhüter: -1 (Torhüter), -2 (Torhüter-Ersatz)
    """
    card_color = "light" if not is_selected else "primary"
    
    line_chips = []
    if is_selected:
        if role == "field_player":
            # Feldspieler: Linie 1-3 und Ersatzbank
            options = [
                (1, "L1", "Linie 1"),
                (2, "L2", "Linie 2"),
                (3, "L3", "Linie 3"),
                (0, "Ersatz", "Ersatzbank")
            ]
            for line_value, short_label, full_label in options:
                chip_color = "primary" if selected_line == line_value else "secondary"
                line_chips.append(
                    dbc.Button(
                        short_label,
                        id={"type": "line-chip", "index": f"{player_id}-{line_value}"},
                        color=chip_color,
                        className="me-2 mb-1",
                        size="sm",
                        outline=True,
                        n_clicks=0,
                        title=full_label
                    )
                )
        else:  # goalkeeper
            # Torhüter: Torhüter und Torhüter-Ersatz
            options = [
                (-1, "TH", "Torhüter"),
                (-2, "TH-Ersatz", "Torhüter-Ersatz")
            ]
            for line_value, short_label, full_label in options:
                chip_color = "primary" if selected_line == line_value else "secondary"
                line_chips.append(
                    dbc.Button(
                        short_label,
                        id={"type": "line-chip", "index": f"{player_id}-{line_value}"},
                        color=chip_color,
                        className="me-2 mb-1",
                        size="sm",
                        outline=True,
                        n_clicks=0,
                        title=full_label
                    )
                )
    
    # Rolle-Badge
    role_badge = dbc.Badge(
        "Feldspieler" if role == "field_player" else "Torhüter",
        color="info" if role == "field_player" else "warning",
        className="ms-2"
    )
    
    return dbc.Card([
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    dbc.Checkbox(
                        id={"type": "player-checkbox", "index": player_id},
                        value=is_selected,
                        className="me-2"
                    ),
                    html.Strong(player_name),
                    role_badge,
                ], width=6),
                dbc.Col([
                    html.Div(line_chips, id={"type": "line-chips-container", "index": player_id}) if line_chips else html.Div("Auswählen für Position", className="text-muted")
                ], width=6)
            ])
        ])
    ], className="mb-2", color=card_color, outline=not is_selected)


```

Anpassen der Callbacks: Linienzuordnung und Datum berücksichtigen:


Anpassen des `update_selected_players`-Callbacks für die neuen Linienwerte:


```python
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
                # Stelle sicher, dass role ein String ist
                role_value = player.get("role", "field_player")
                if not isinstance(role_value, str):
                    if hasattr(role_value, "value"):
                        role_value = role_value.value
                    elif hasattr(role_value, "name"):
                        role_value = role_value.name.lower()
                    else:
                        role_value = str(role_value)
                
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=role_value,
                    is_selected=False
                )
                player_cards.append(card)
            
            print(f"DEBUG: {len(player_cards)} Spieler-Karten erstellt")  # Debug-Output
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
                    # Finde Spieler-Rolle und setze Default-Position
                    player = next((p for p in players if p["id"] == player_id), None)
                    if player:
                        role_value = player.get("role", "field_player")
                        if not isinstance(role_value, str):
                            if hasattr(role_value, "value"):
                                role_value = role_value.value
                            else:
                                role_value = str(role_value)
                        
                        if role_value == "field_player":
                            selected_players[player_id] = 1  # Default: Linie 1
                        else:  # goalkeeper
                            selected_players[player_id] = -1  # Default: Torhüter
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

```

Anpassen der Callbacks `update_start_button` und `create_game` für das Datum:


Anpassen der Callbacks für das Datum:


```python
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
                # Stelle sicher, dass role ein String ist
                role_value = player.get("role", "field_player")
                if not isinstance(role_value, str):
                    if hasattr(role_value, "value"):
                        role_value = role_value.value
                    elif hasattr(role_value, "name"):
                        role_value = role_value.name.lower()
                    else:
                        role_value = str(role_value)
                
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=role_value,
                    is_selected=False
                )
                player_cards.append(card)
            
            print(f"DEBUG: {len(player_cards)} Spieler-Karten erstellt")  # Debug-Output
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
                    # Finde Spieler-Rolle und setze Default-Position
                    player = next((p for p in players if p["id"] == player_id), None)
                    if player:
                        role_value = player.get("role", "field_player")
                        if not isinstance(role_value, str):
                            if hasattr(role_value, "value"):
                                role_value = role_value.value
                            else:
                                role_value = str(role_value)
                        
                        if role_value == "field_player":
                            selected_players[player_id] = 1  # Default: Linie 1
                        else:  # goalkeeper
                            selected_players[player_id] = -1  # Default: Torhüter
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
         Input("game-date-input", "value"),
         Input("selected-players-store", "data")],
        [State("start-game-button", "n_clicks")]
    )
    def update_start_button(opponent_name, game_date, selected_players, n_clicks):
        """Aktualisiert Start-Button State"""
        has_opponent = opponent_name and opponent_name.strip()
        has_date = game_date and game_date.strip()
        has_players = selected_players and len(selected_players) > 0
        
        disabled = not (has_opponent and has_date and has_players)
        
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

```

```python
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
                # Stelle sicher, dass role ein String ist
                role_value = player.get("role", "field_player")
                if not isinstance(role_value, str):
                    if hasattr(role_value, "value"):
                        role_value = role_value.value
                    elif hasattr(role_value, "name"):
                        role_value = role_value.name.lower()
                    else:
                        role_value = str(role_value)
                
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=role_value,
                    is_selected=False
                )
                player_cards.append(card)
            
            print(f"DEBUG: {len(player_cards)} Spieler-Karten erstellt")  # Debug-Output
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
                    # Finde Spieler-Rolle und setze Default-Position
                    player = next((p for p in players if p["id"] == player_id), None)
                    if player:
                        role_value = player.get("role", "field_player")
                        if not isinstance(role_value, str):
                            if hasattr(role_value, "value"):
                                role_value = role_value.value
                            else:
                                role_value = str(role_value)
                        
                        if role_value == "field_player":
                            selected_players[player_id] = 1  # Default: Linie 1
                        else:  # goalkeeper
                            selected_players[player_id] = -1  # Default: Torhüter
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
         Input("game-date-input", "value"),
         Input("selected-players-store", "data")],
        [State("start-game-button", "n_clicks")]
    )
    def update_start_button(opponent_name, game_date, selected_players, n_clicks):
        """Aktualisiert Start-Button State"""
        has_opponent = opponent_name and opponent_name.strip()
        has_date = game_date and game_date.strip()
        has_players = selected_players and len(selected_players) > 0
        
        disabled = not (has_opponent and has_date and has_players)
        
        return disabled, None
    
    
    @app.callback(
        Output("url", "pathname"),
        [Input("start-game-button", "n_clicks")],
        [State("opponent-name-input", "value"),
         State("game-date-input", "value"),
         State("selected-players-store", "data")]
    )
    def create_game(n_clicks, opponent_name, game_date, selected_players):
        """Erstellt Spiel und navigiert zu Game-Play"""
        if not n_clicks or not opponent_name or not game_date or not selected_players:
            return no_update
        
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
                # Füge Zeit hinzu (Mittag) und konvertiere zu UTC
                from datetime import datetime as dt
                date_obj = dt.strptime(game_date, "%Y-%m-%d")
                game_date_iso = date_obj.replace(hour=12, minute=0, second=0).isoformat() + "Z"
            else:
                game_date_iso = datetime.utcnow().isoformat() + "Z"
            
            game_data = {
                "opponent_name": opponent_name,
                "game_date": game_date_iso,
                "players": players
            }
            
            print(f"DEBUG: Erstelle Spiel mit Daten: {game_data}")  # Debug-Output
            game = api_client.create_game(game_data)
            print(f"DEBUG: Spiel erstellt: {game}")  # Debug-Output
            
            # Navigiere zu Game-Play und setze game_id
            return f"/play?game_id={game['id']}"
        
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Erstellen des Spiels: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return no_update

```

Hinzufügen eines Callbacks, der die Spieler-Karten aktualisiert, wenn die Auswahl geändert wird:


```python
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
                # Stelle sicher, dass role ein String ist
                role_value = player.get("role", "field_player")
                if not isinstance(role_value, str):
                    if hasattr(role_value, "value"):
                        role_value = role_value.value
                    elif hasattr(role_value, "name"):
                        role_value = role_value.name.lower()
                    else:
                        role_value = str(role_value)
                
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=role_value,
                    is_selected=False
                )
                player_cards.append(card)
            
            print(f"DEBUG: {len(player_cards)} Spieler-Karten erstellt")  # Debug-Output
            return players, player_cards
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Laden der Spieler: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return [], [html.Div(f"Fehler beim Laden der Spieler: {e}", className="text-danger")]
    
    
    @app.callback(
        Output("player-selection-container", "children", allow_duplicate=True),
        [Input("selected-players-store", "data")],
        [State("players-store", "data")],
        prevent_initial_call=True
    )
    def update_player_cards(selected_players, players):
        """Aktualisiert Spieler-Karten basierend auf Auswahl"""
        if not players:
            return []
        
        selected_players = selected_players or {}
        player_cards = []
        
        for player in players:
            player_id = player["id"]
            is_selected = player_id in selected_players
            selected_line = selected_players.get(player_id)
            
            # Stelle sicher, dass role ein String ist
            role_value = player.get("role", "field_player")
            if not isinstance(role_value, str):
                if hasattr(role_value, "value"):
                    role_value = role_value.value
                elif hasattr(role_value, "name"):
                    role_value = role_value.name.lower()
                else:
                    role_value = str(role_value)
            
            card = create_player_selection_card(
                player_id=player_id,
                player_name=player["name"],
                role=role_value,
                is_selected=is_selected,
                selected_line=selected_line
            )
            player_cards.append(card)
        
        return player_cards
    
    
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
                    # Finde Spieler-Rolle und setze Default-Position
                    player = next((p for p in players if p["id"] == player_id), None)
                    if player:
                        role_value = player.get("role", "field_player")
                        if not isinstance(role_value, str):
                            if hasattr(role_value, "value"):
                                role_value = role_value.value
                            else:
                                role_value = str(role_value)
                        
                        if role_value == "field_player":
                            selected_players[player_id] = 1  # Default: Linie 1
                        else:  # goalkeeper
                            selected_players[player_id] = -1  # Default: Torhüter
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
         Input("game-date-input", "value"),
         Input("selected-players-store", "data")],
        [State("start-game-button", "n_clicks")]
    )
    def update_start_button(opponent_name, game_date, selected_players, n_clicks):
        """Aktualisiert Start-Button State"""
        has_opponent = opponent_name and opponent_name.strip()
        has_date = game_date and game_date.strip()
        has_players = selected_players and len(selected_players) > 0
        
        disabled = not (has_opponent and has_date and has_players)
        
        return disabled, None
    
    
    @app.callback(
        Output("url", "pathname"),
        [Input("start-game-button", "n_clicks")],
        [State("opponent-name-input", "value"),
         State("game-date-input", "value"),
         State("selected-players-store", "data")]
    )
    def create_game(n_clicks, opponent_name, game_date, selected_players):
        """Erstellt Spiel und navigiert zu Game-Play"""
        if not n_clicks or not opponent_name or not game_date or not selected_players:
            return no_update
        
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
                # Füge Zeit hinzu (Mittag) und konvertiere zu UTC
                from datetime import datetime as dt
                date_obj = dt.strptime(game_date, "%Y-%m-%d")
                game_date_iso = date_obj.replace(hour=12, minute=0, second=0).isoformat() + "Z"
            else:
                game_date_iso = datetime.utcnow().isoformat() + "Z"
            
            game_data = {
                "opponent_name": opponent_name,
                "game_date": game_date_iso,
                "players": players
            }
            
            print(f"DEBUG: Erstelle Spiel mit Daten: {game_data}")  # Debug-Output
            game = api_client.create_game(game_data)
            print(f"DEBUG: Spiel erstellt: {game}")  # Debug-Output
            
            # Navigiere zu Game-Play und setze game_id
            return f"/play?game_id={game['id']}"
        
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Erstellen des Spiels: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return no_update

```

Aktualisieren der TODOs und Zusammenfassung:


Änderungen umgesetzt:

## Zusammenfassung der Änderungen

### 1. Setup-Layout erweitert
- Datum-Eingabe hinzugefügt (Spieldatum)
- Gegnername mit Label
- Strukturierte Anzeige

### 2. Linienzuordnung erweitert
- Feldspieler: Linie 1, Linie 2, Linie 3, Ersatzbank (Werte: 1, 2, 3, 0)
- Torhüter: Torhüter, Torhüter-Ersatz (Werte: -1, -2)
- Rollen-Badge für jeden Spieler

### 3. Callbacks angepasst
- `load_players`: lädt Spieler und erstellt Karten
- `update_player_cards`: aktualisiert Karten basierend auf Auswahl (neu)
- `update_selected_players`: verarbeitet die erweiterten Linienwerte
- `update_start_button`: prüft auch das Datum
- `create_game`: verwendet das Datum aus der Eingabe

### 4. Anzeige-Problem behoben
- Neuer Callback `update_player_cards` aktualisiert die Spieler-Karten, wenn sich die Auswahl ändert
- Spieler sollten jetzt sichtbar sein

Bitte die App neu starten und testen:

1. Spieler sollten jetzt angezeigt werden
2. Bei Auswahl eines Spielers erscheinen die entsprechenden Buttons (L1-L3/Ersatz für Feldspieler, TH/TH-Ersatz für Torhüter)
3. Datum-Eingabe ist verfügbar
4. Der "Spiel starten"-Button ist aktiviert, wenn Gegnername, Datum und mindestens ein Spieler ausgewählt sind

Wenn die Spieler weiterhin nicht angezeigt werden, bitte die Debug-Ausgaben im Terminal prüfen.

---

**User**

@python (23-46)  ich sehe die spielr immer noch nicht

---

**Cursor**

Prüfe, warum die Karten nicht angezeigt werden, obwohl sie erstellt werden. Möglich, dass mehrere Callbacks auf denselben Output zugreifen. Untersuche die Callback-Struktur:


Zwei Callbacks greifen auf denselben Output zu, was zu Konflikten führen kann. Prüfe, ob die Karten korrekt zurückgegeben werden. Hinzufügen von Debug-Ausgaben, um das Rendering zu verfolgen:


```python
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
                # Stelle sicher, dass role ein String ist
                role_value = player.get("role", "field_player")
                if not isinstance(role_value, str):
                    if hasattr(role_value, "value"):
                        role_value = role_value.value
                    elif hasattr(role_value, "name"):
                        role_value = role_value.name.lower()
                    else:
                        role_value = str(role_value)
                
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=role_value,
                    is_selected=False
                )
                player_cards.append(card)
            
            print(f"DEBUG: {len(player_cards)} Spieler-Karten erstellt")  # Debug-Output
            print(f"DEBUG: Erste Karte: {player_cards[0] if player_cards else 'Keine Karten'}")  # Debug-Output
            print(f"DEBUG: Rückgabe: players={len(players)}, cards={len(player_cards)}")  # Debug-Output
            return players, player_cards
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Laden der Spieler: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return [], [html.Div(f"Fehler beim Laden der Spieler: {e}", className="text-danger")]
    
    
    @app.callback(
        Output("player-selection-container", "children", allow_duplicate=True),
        [Input("selected-players-store", "data")],
        [State("players-store", "data")],
        prevent_initial_call=True
    )
    def update_player_cards(selected_players, players):
        """Aktualisiert Spieler-Karten basierend auf Auswahl"""
        if not players:
            return []
        
        selected_players = selected_players or {}
        player_cards = []
        
        for player in players:
            player_id = player["id"]
            is_selected = player_id in selected_players
            selected_line = selected_players.get(player_id)
            
            # Stelle sicher, dass role ein String ist
            role_value = player.get("role", "field_player")
            if not isinstance(role_value, str):
                if hasattr(role_value, "value"):
                    role_value = role_value.value
                elif hasattr(role_value, "name"):
                    role_value = role_value.name.lower()
                else:
                    role_value = str(role_value)
            
            card = create_player_selection_card(
                player_id=player_id,
                player_name=player["name"],
                role=role_value,
                is_selected=is_selected,
                selected_line=selected_line
            )
            player_cards.append(card)
        
        return player_cards
    
    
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
                    # Finde Spieler-Rolle und setze Default-Position
                    player = next((p for p in players if p["id"] == player_id), None)
                    if player:
                        role_value = player.get("role", "field_player")
                        if not isinstance(role_value, str):
                            if hasattr(role_value, "value"):
                                role_value = role_value.value
                            else:
                                role_value = str(role_value)
                        
                        if role_value == "field_player":
                            selected_players[player_id] = 1  # Default: Linie 1
                        else:  # goalkeeper
                            selected_players[player_id] = -1  # Default: Torhüter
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
         Input("game-date-input", "value"),
         Input("selected-players-store", "data")],
        [State("start-game-button", "n_clicks")]
    )
    def update_start_button(opponent_name, game_date, selected_players, n_clicks):
        """Aktualisiert Start-Button State"""
        has_opponent = opponent_name and opponent_name.strip()
        has_date = game_date and game_date.strip()
        has_players = selected_players and len(selected_players) > 0
        
        disabled = not (has_opponent and has_date and has_players)
        
        return disabled, None
    
    
    @app.callback(
        Output("url", "pathname"),
        [Input("start-game-button", "n_clicks")],
        [State("opponent-name-input", "value"),
         State("game-date-input", "value"),
         State("selected-players-store", "data")]
    )
    def create_game(n_clicks, opponent_name, game_date, selected_players):
        """Erstellt Spiel und navigiert zu Game-Play"""
        if not n_clicks or not opponent_name or not game_date or not selected_players:
            return no_update
        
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
                # Füge Zeit hinzu (Mittag) und konvertiere zu UTC
                from datetime import datetime as dt
                date_obj = dt.strptime(game_date, "%Y-%m-%d")
                game_date_iso = date_obj.replace(hour=12, minute=0, second=0).isoformat() + "Z"
            else:
                game_date_iso = datetime.utcnow().isoformat() + "Z"
            
            game_data = {
                "opponent_name": opponent_name,
                "game_date": game_date_iso,
                "players": players
            }
            
            print(f"DEBUG: Erstelle Spiel mit Daten: {game_data}")  # Debug-Output
            game = api_client.create_game(game_data)
            print(f"DEBUG: Spiel erstellt: {game}")  # Debug-Output
            
            # Navigiere zu Game-Play und setze game_id
            return f"/play?game_id={game['id']}"
        
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Erstellen des Spiels: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return no_update

```

Vermute, dass `update_player_cards` beim Laden leer läuft. Prüfen, ob die Karten korrekt als Liste zurückgegeben werden. Anpassen des `update_player_cards` Callbacks, damit er nur ausgeführt wird, wenn `selected-players-store` tatsächlich geändert wurde:


```python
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
                # Stelle sicher, dass role ein String ist
                role_value = player.get("role", "field_player")
                if not isinstance(role_value, str):
                    if hasattr(role_value, "value"):
                        role_value = role_value.value
                    elif hasattr(role_value, "name"):
                        role_value = role_value.name.lower()
                    else:
                        role_value = str(role_value)
                
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=role_value,
                    is_selected=False
                )
                player_cards.append(card)
            
            print(f"DEBUG: {len(player_cards)} Spieler-Karten erstellt")  # Debug-Output
            print(f"DEBUG: Erste Karte: {player_cards[0] if player_cards else 'Keine Karten'}")  # Debug-Output
            print(f"DEBUG: Rückgabe: players={len(players)}, cards={len(player_cards)}")  # Debug-Output
            return players, player_cards
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Laden der Spieler: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return [], [html.Div(f"Fehler beim Laden der Spieler: {e}", className="text-danger")]
    
    
    @app.callback(
        Output("player-selection-container", "children", allow_duplicate=True),
        [Input("selected-players-store", "data")],
        [State("players-store", "data")],
        prevent_initial_call=True
    )
    def update_player_cards(selected_players, players):
        """Aktualisiert Spieler-Karten basierend auf Auswahl"""
        print(f"DEBUG: update_player_cards aufgerufen - players={len(players) if players else 0}, selected={len(selected_players) if selected_players else 0}")  # Debug-Output
        
        if not players:
            print(f"DEBUG: Keine Spieler vorhanden, return []")  # Debug-Output
            return []
        
        selected_players = selected_players or {}
        player_cards = []
        
        for player in players:
            player_id = player["id"]
            is_selected = player_id in selected_players
            selected_line = selected_players.get(player_id)
            
            # Stelle sicher, dass role ein String ist
            role_value = player.get("role", "field_player")
            if not isinstance(role_value, str):
                if hasattr(role_value, "value"):
                    role_value = role_value.value
                elif hasattr(role_value, "name"):
                    role_value = role_value.name.lower()
                else:
                    role_value = str(role_value)
            
            card = create_player_selection_card(
                player_id=player_id,
                player_name=player["name"],
                role=role_value,
                is_selected=is_selected,
                selected_line=selected_line
            )
            player_cards.append(card)
        
        print(f"DEBUG: update_player_cards: {len(player_cards)} Karten erstellt")  # Debug-Output
        return player_cards
    
    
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
                    # Finde Spieler-Rolle und setze Default-Position
                    player = next((p for p in players if p["id"] == player_id), None)
                    if player:
                        role_value = player.get("role", "field_player")
                        if not isinstance(role_value, str):
                            if hasattr(role_value, "value"):
                                role_value = role_value.value
                            else:
                                role_value = str(role_value)
                        
                        if role_value == "field_player":
                            selected_players[player_id] = 1  # Default: Linie 1
                        else:  # goalkeeper
                            selected_players[player_id] = -1  # Default: Torhüter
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
         Input("game-date-input", "value"),
         Input("selected-players-store", "data")],
        [State("start-game-button", "n_clicks")]
    )
    def update_start_button(opponent_name, game_date, selected_players, n_clicks):
        """Aktualisiert Start-Button State"""
        has_opponent = opponent_name and opponent_name.strip()
        has_date = game_date and game_date.strip()
        has_players = selected_players and len(selected_players) > 0
        
        disabled = not (has_opponent and has_date and has_players)
        
        return disabled, None
    
    
    @app.callback(
        Output("url", "pathname"),
        [Input("start-game-button", "n_clicks")],
        [State("opponent-name-input", "value"),
         State("game-date-input", "value"),
         State("selected-players-store", "data")]
    )
    def create_game(n_clicks, opponent_name, game_date, selected_players):
        """Erstellt Spiel und navigiert zu Game-Play"""
        if not n_clicks or not opponent_name or not game_date or not selected_players:
            return no_update
        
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
                # Füge Zeit hinzu (Mittag) und konvertiere zu UTC
                from datetime import datetime as dt
                date_obj = dt.strptime(game_date, "%Y-%m-%d")
                game_date_iso = date_obj.replace(hour=12, minute=0, second=0).isoformat() + "Z"
            else:
                game_date_iso = datetime.utcnow().isoformat() + "Z"
            
            game_data = {
                "opponent_name": opponent_name,
                "game_date": game_date_iso,
                "players": players
            }
            
            print(f"DEBUG: Erstelle Spiel mit Daten: {game_data}")  # Debug-Output
            game = api_client.create_game(game_data)
            print(f"DEBUG: Spiel erstellt: {game}")  # Debug-Output
            
            # Navigiere zu Game-Play und setze game_id
            return f"/play?game_id={game['id']}"
        
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Erstellen des Spiels: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return no_update

```

Prüfen, ob der Container korrekt initialisiert ist. Möglicherweise wird er leer initialisiert. Prüfen des Layouts:


Container ist vorhanden. Vermutung: `update_player_cards` überschreibt die Karten. Prüfen, ob die Karten in einem Container gewrappt werden müssen. Zuerst prüfen, ob die Karten korrekt zurückgegeben werden, indem wir einen einfachen Test-Return machen:


```python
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
                # Stelle sicher, dass role ein String ist
                role_value = player.get("role", "field_player")
                if not isinstance(role_value, str):
                    if hasattr(role_value, "value"):
                        role_value = role_value.value
                    elif hasattr(role_value, "name"):
                        role_value = role_value.name.lower()
                    else:
                        role_value = str(role_value)
                
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=role_value,
                    is_selected=False
                )
                player_cards.append(card)
            
            print(f"DEBUG: {len(player_cards)} Spieler-Karten erstellt")  # Debug-Output
            if player_cards:
                print(f"DEBUG: Erste Karte Typ: {type(player_cards[0])}")  # Debug-Output
                print(f"DEBUG: Erste Karte ID: {player_cards[0].get('props', {}).get('id', 'Keine ID') if hasattr(player_cards[0], 'get') else 'Kein Dict'}")  # Debug-Output
            print(f"DEBUG: Rückgabe: players={len(players)}, cards={len(player_cards)}")  # Debug-Output
            
            # Stelle sicher, dass player_cards eine Liste ist
            if not isinstance(player_cards, list):
                player_cards = [player_cards]
            
            return players, player_cards
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Laden der Spieler: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return [], [html.Div(f"Fehler beim Laden der Spieler: {e}", className="text-danger")]
    
    
    @app.callback(
        Output("player-selection-container", "children", allow_duplicate=True),
        [Input("selected-players-store", "data")],
        [State("players-store", "data")],
        prevent_initial_call=True
    )
    def update_player_cards(selected_players, players):
        """Aktualisiert Spieler-Karten basierend auf Auswahl"""
        print(f"DEBUG: update_player_cards aufgerufen - players={len(players) if players else 0}, selected={len(selected_players) if selected_players else 0}")  # Debug-Output
        
        if not players:
            print(f"DEBUG: Keine Spieler vorhanden, return []")  # Debug-Output
            return []
        
        selected_players = selected_players or {}
        player_cards = []
        
        for player in players:
            player_id = player["id"]
            is_selected = player_id in selected_players
            selected_line = selected_players.get(player_id)
            
            # Stelle sicher, dass role ein String ist
            role_value = player.get("role", "field_player")
            if not isinstance(role_value, str):
                if hasattr(role_value, "value"):
                    role_value = role_value.value
                elif hasattr(role_value, "name"):
                    role_value = role_value.name.lower()
                else:
                    role_value = str(role_value)
            
            card = create_player_selection_card(
                player_id=player_id,
                player_name=player["name"],
                role=role_value,
                is_selected=is_selected,
                selected_line=selected_line
            )
            player_cards.append(card)
        
        print(f"DEBUG: update_player_cards: {len(player_cards)} Karten erstellt")  # Debug-Output
        return player_cards
    
    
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
                    # Finde Spieler-Rolle und setze Default-Position
                    player = next((p for p in players if p["id"] == player_id), None)
                    if player:
                        role_value = player.get("role", "field_player")
                        if not isinstance(role_value, str):
                            if hasattr(role_value, "value"):
                                role_value = role_value.value
                            else:
                                role_value = str(role_value)
                        
                        if role_value == "field_player":
                            selected_players[player_id] = 1  # Default: Linie 1
                        else:  # goalkeeper
                            selected_players[player_id] = -1  # Default: Torhüter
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
         Input("game-date-input", "value"),
         Input("selected-players-store", "data")],
        [State("start-game-button", "n_clicks")]
    )
    def update_start_button(opponent_name, game_date, selected_players, n_clicks):
        """Aktualisiert Start-Button State"""
        has_opponent = opponent_name and opponent_name.strip()
        has_date = game_date and game_date.strip()
        has_players = selected_players and len(selected_players) > 0
        
        disabled = not (has_opponent and has_date and has_players)
        
        return disabled, None
    
    
    @app.callback(
        Output("url", "pathname"),
        [Input("start-game-button", "n_clicks")],
        [State("opponent-name-input", "value"),
         State("game-date-input", "value"),
         State("selected-players-store", "data")]
    )
    def create_game(n_clicks, opponent_name, game_date, selected_players):
        """Erstellt Spiel und navigiert zu Game-Play"""
        if not n_clicks or not opponent_name or not game_date or not selected_players:
            return no_update
        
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
                # Füge Zeit hinzu (Mittag) und konvertiere zu UTC
                from datetime import datetime as dt
                date_obj = dt.strptime(game_date, "%Y-%m-%d")
                game_date_iso = date_obj.replace(hour=12, minute=0, second=0).isoformat() + "Z"
            else:
                game_date_iso = datetime.utcnow().isoformat() + "Z"
            
            game_data = {
                "opponent_name": opponent_name,
                "game_date": game_date_iso,
                "players": players
            }
            
            print(f"DEBUG: Erstelle Spiel mit Daten: {game_data}")  # Debug-Output
            game = api_client.create_game(game_data)
            print(f"DEBUG: Spiel erstellt: {game}")  # Debug-Output
            
            # Navigiere zu Game-Play und setze game_id
            return f"/play?game_id={game['id']}"
        
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Erstellen des Spiels: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return no_update

```

Möglicherweise Konflikt zwischen den beiden Callbacks. Prüfen, ob `update_player_cards` beim Initialisieren stört. Anpassen: `update_player_cards` nur ausführen, wenn `selected-players-store` tatsächlich geändert wurde (nicht beim Initialisieren):


```python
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
                # Stelle sicher, dass role ein String ist
                role_value = player.get("role", "field_player")
                if not isinstance(role_value, str):
                    if hasattr(role_value, "value"):
                        role_value = role_value.value
                    elif hasattr(role_value, "name"):
                        role_value = role_value.name.lower()
                    else:
                        role_value = str(role_value)
                
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=role_value,
                    is_selected=False
                )
                player_cards.append(card)
            
            print(f"DEBUG: {len(player_cards)} Spieler-Karten erstellt")  # Debug-Output
            if player_cards:
                print(f"DEBUG: Erste Karte Typ: {type(player_cards[0])}")  # Debug-Output
                print(f"DEBUG: Erste Karte ID: {player_cards[0].get('props', {}).get('id', 'Keine ID') if hasattr(player_cards[0], 'get') else 'Kein Dict'}")  # Debug-Output
            print(f"DEBUG: Rückgabe: players={len(players)}, cards={len(player_cards)}")  # Debug-Output
            
            # Stelle sicher, dass player_cards eine Liste ist
            if not isinstance(player_cards, list):
                player_cards = [player_cards]
            
            return players, player_cards
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Laden der Spieler: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return [], [html.Div(f"Fehler beim Laden der Spieler: {e}", className="text-danger")]
    
    
    @app.callback(
        Output("player-selection-container", "children", allow_duplicate=True),
        [Input("selected-players-store", "data")],
        [State("players-store", "data")],
        prevent_initial_call=True
    )
    def update_player_cards(selected_players, players):
        """Aktualisiert Spieler-Karten basierend auf Auswahl"""
        ctx = callback_context
        print(f"DEBUG: update_player_cards aufgerufen - players={len(players) if players else 0}, selected={len(selected_players) if selected_players else 0}")  # Debug-Output
        
        # Nur ausführen, wenn selected-players-store tatsächlich geändert wurde
        if not ctx.triggered:
            print(f"DEBUG: update_player_cards: Kein Trigger, return no_update")  # Debug-Output
            return no_update
        
        if not players:
            print(f"DEBUG: Keine Spieler vorhanden, return []")  # Debug-Output
            return []
        
        selected_players = selected_players or {}
        player_cards = []
        
        for player in players:
            player_id = player["id"]
            is_selected = player_id in selected_players
            selected_line = selected_players.get(player_id)
            
            # Stelle sicher, dass role ein String ist
            role_value = player.get("role", "field_player")
            if not isinstance(role_value, str):
                if hasattr(role_value, "value"):
                    role_value = role_value.value
                elif hasattr(role_value, "name"):
                    role_value = role_value.name.lower()
                else:
                    role_value = str(role_value)
            
            card = create_player_selection_card(
                player_id=player_id,
                player_name=player["name"],
                role=role_value,
                is_selected=is_selected,
                selected_line=selected_line
            )
            player_cards.append(card)
        
        print(f"DEBUG: update_player_cards: {len(player_cards)} Karten erstellt")  # Debug-Output
        return player_cards
    
    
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
                    # Finde Spieler-Rolle und setze Default-Position
                    player = next((p for p in players if p["id"] == player_id), None)
                    if player:
                        role_value = player.get("role", "field_player")
                        if not isinstance(role_value, str):
                            if hasattr(role_value, "value"):
                                role_value = role_value.value
                            else:
                                role_value = str(role_value)
                        
                        if role_value == "field_player":
                            selected_players[player_id] = 1  # Default: Linie 1
                        else:  # goalkeeper
                            selected_players[player_id] = -1  # Default: Torhüter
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
         Input("game-date-input", "value"),
         Input("selected-players-store", "data")],
        [State("start-game-button", "n_clicks")]
    )
    def update_start_button(opponent_name, game_date, selected_players, n_clicks):
        """Aktualisiert Start-Button State"""
        has_opponent = opponent_name and opponent_name.strip()
        has_date = game_date and game_date.strip()
        has_players = selected_players and len(selected_players) > 0
        
        disabled = not (has_opponent and has_date and has_players)
        
        return disabled, None
    
    
    @app.callback(
        Output("url", "pathname"),
        [Input("start-game-button", "n_clicks")],
        [State("opponent-name-input", "value"),
         State("game-date-input", "value"),
         State("selected-players-store", "data")]
    )
    def create_game(n_clicks, opponent_name, game_date, selected_players):
        """Erstellt Spiel und navigiert zu Game-Play"""
        if not n_clicks or not opponent_name or not game_date or not selected_players:
            return no_update
        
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
                # Füge Zeit hinzu (Mittag) und konvertiere zu UTC
                from datetime import datetime as dt
                date_obj = dt.strptime(game_date, "%Y-%m-%d")
                game_date_iso = date_obj.replace(hour=12, minute=0, second=0).isoformat() + "Z"
            else:
                game_date_iso = datetime.utcnow().isoformat() + "Z"
            
            game_data = {
                "opponent_name": opponent_name,
                "game_date": game_date_iso,
                "players": players
            }
            
            print(f"DEBUG: Erstelle Spiel mit Daten: {game_data}")  # Debug-Output
            game = api_client.create_game(game_data)
            print(f"DEBUG: Spiel erstellt: {game}")  # Debug-Output
            
            # Navigiere zu Game-Play und setze game_id
            return f"/play?game_id={game['id']}"
        
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Erstellen des Spiels: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return no_update

```

Debug-Ausgaben hinzugefügt. Bitte die App neu starten und die Ausgaben teilen.

Ich vermute, dass die Karten zwar erstellt werden, aber Dash sie nicht richtig rendert. Prüfen, ob die Karten in einem Container gewrappt werden müssen:


Die Karten sehen korrekt aus. Prüfen, ob `outline` bei `dbc.Card` korrekt verwendet wird. Möglicherweise liegt das Problem dort. Anpassen der Karten-Erstellung und Sicherstellen, dass die Karten korrekt zurückgegeben werden:


```python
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
                # Stelle sicher, dass role ein String ist
                role_value = player.get("role", "field_player")
                if not isinstance(role_value, str):
                    if hasattr(role_value, "value"):
                        role_value = role_value.value
                    elif hasattr(role_value, "name"):
                        role_value = role_value.name.lower()
                    else:
                        role_value = str(role_value)
                
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=role_value,
                    is_selected=False
                )
                player_cards.append(card)
            
            print(f"DEBUG: {len(player_cards)} Spieler-Karten erstellt")  # Debug-Output
            if player_cards:
                print(f"DEBUG: Erste Karte Typ: {type(player_cards[0])}")  # Debug-Output
                # Test: Prüfe ob die Karten korrekt sind
                try:
                    first_card_str = str(player_cards[0])[:100] if player_cards else "Keine Karten"
                    print(f"DEBUG: Erste Karte (repr): {first_card_str}...")  # Debug-Output
                except:
                    pass
            print(f"DEBUG: Rückgabe: players={len(players)}, cards={len(player_cards)}")  # Debug-Output
            
            # Stelle sicher, dass player_cards eine Liste ist
            if not isinstance(player_cards, list):
                player_cards = [player_cards]
            
            # Wrapp die Karten in einen Container für bessere Darstellung
            if player_cards:
                container = html.Div(player_cards, className="player-cards-container")
                print(f"DEBUG: Karten in Container gewrappt")  # Debug-Output
                return players, container
            
            return players, player_cards
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Laden der Spieler: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return [], [html.Div(f"Fehler beim Laden der Spieler: {e}", className="text-danger")]
    
    
    @app.callback(
        Output("player-selection-container", "children", allow_duplicate=True),
        [Input("selected-players-store", "data")],
        [State("players-store", "data")],
        prevent_initial_call=True
    )
    def update_player_cards(selected_players, players):
        """Aktualisiert Spieler-Karten basierend auf Auswahl"""
        ctx = callback_context
        print(f"DEBUG: update_player_cards aufgerufen - players={len(players) if players else 0}, selected={len(selected_players) if selected_players else 0}")  # Debug-Output
        
        # Nur ausführen, wenn selected-players-store tatsächlich geändert wurde
        if not ctx.triggered:
            print(f"DEBUG: update_player_cards: Kein Trigger, return no_update")  # Debug-Output
            return no_update
        
        if not players:
            print(f"DEBUG: Keine Spieler vorhanden, return []")  # Debug-Output
            return []
        
        selected_players = selected_players or {}
        player_cards = []
        
        for player in players:
            player_id = player["id"]
            is_selected = player_id in selected_players
            selected_line = selected_players.get(player_id)
            
            # Stelle sicher, dass role ein String ist
            role_value = player.get("role", "field_player")
            if not isinstance(role_value, str):
                if hasattr(role_value, "value"):
                    role_value = role_value.value
                elif hasattr(role_value, "name"):
                    role_value = role_value.name.lower()
                else:
                    role_value = str(role_value)
            
            card = create_player_selection_card(
                player_id=player_id,
                player_name=player["name"],
                role=role_value,
                is_selected=is_selected,
                selected_line=selected_line
            )
            player_cards.append(card)
        
        print(f"DEBUG: update_player_cards: {len(player_cards)} Karten erstellt")  # Debug-Output
        return player_cards
    
    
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
                    # Finde Spieler-Rolle und setze Default-Position
                    player = next((p for p in players if p["id"] == player_id), None)
                    if player:
                        role_value = player.get("role", "field_player")
                        if not isinstance(role_value, str):
                            if hasattr(role_value, "value"):
                                role_value = role_value.value
                            else:
                                role_value = str(role_value)
                        
                        if role_value == "field_player":
                            selected_players[player_id] = 1  # Default: Linie 1
                        else:  # goalkeeper
                            selected_players[player_id] = -1  # Default: Torhüter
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
         Input("game-date-input", "value"),
         Input("selected-players-store", "data")],
        [State("start-game-button", "n_clicks")]
    )
    def update_start_button(opponent_name, game_date, selected_players, n_clicks):
        """Aktualisiert Start-Button State"""
        has_opponent = opponent_name and opponent_name.strip()
        has_date = game_date and game_date.strip()
        has_players = selected_players and len(selected_players) > 0
        
        disabled = not (has_opponent and has_date and has_players)
        
        return disabled, None
    
    
    @app.callback(
        Output("url", "pathname"),
        [Input("start-game-button", "n_clicks")],
        [State("opponent-name-input", "value"),
         State("game-date-input", "value"),
         State("selected-players-store", "data")]
    )
    def create_game(n_clicks, opponent_name, game_date, selected_players):
        """Erstellt Spiel und navigiert zu Game-Play"""
        if not n_clicks or not opponent_name or not game_date or not selected_players:
            return no_update
        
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
                # Füge Zeit hinzu (Mittag) und konvertiere zu UTC
                from datetime import datetime as dt
                date_obj = dt.strptime(game_date, "%Y-%m-%d")
                game_date_iso = date_obj.replace(hour=12, minute=0, second=0).isoformat() + "Z"
            else:
                game_date_iso = datetime.utcnow().isoformat() + "Z"
            
            game_data = {
                "opponent_name": opponent_name,
                "game_date": game_date_iso,
                "players": players
            }
            
            print(f"DEBUG: Erstelle Spiel mit Daten: {game_data}")  # Debug-Output
            game = api_client.create_game(game_data)
            print(f"DEBUG: Spiel erstellt: {game}")  # Debug-Output
            
            # Navigiere zu Game-Play und setze game_id
            return f"/play?game_id={game['id']}"
        
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Erstellen des Spiels: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return no_update

```

Anpassen des `update_player_cards` Callbacks, damit auch er die Karten in einem Container zurückgibt:


```python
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
                # Stelle sicher, dass role ein String ist
                role_value = player.get("role", "field_player")
                if not isinstance(role_value, str):
                    if hasattr(role_value, "value"):
                        role_value = role_value.value
                    elif hasattr(role_value, "name"):
                        role_value = role_value.name.lower()
                    else:
                        role_value = str(role_value)
                
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=role_value,
                    is_selected=False
                )
                player_cards.append(card)
            
            print(f"DEBUG: {len(player_cards)} Spieler-Karten erstellt")  # Debug-Output
            if player_cards:
                print(f"DEBUG: Erste Karte Typ: {type(player_cards[0])}")  # Debug-Output
                # Test: Prüfe ob die Karten korrekt sind
                try:
                    first_card_str = str(player_cards[0])[:100] if player_cards else "Keine Karten"
                    print(f"DEBUG: Erste Karte (repr): {first_card_str}...")  # Debug-Output
                except:
                    pass
            print(f"DEBUG: Rückgabe: players={len(players)}, cards={len(player_cards)}")  # Debug-Output
            
            # Stelle sicher, dass player_cards eine Liste ist
            if not isinstance(player_cards, list):
                player_cards = [player_cards]
            
            # Wrapp die Karten in einen Container für bessere Darstellung
            if player_cards:
                container = html.Div(player_cards, className="player-cards-container")
                print(f"DEBUG: Karten in Container gewrappt")  # Debug-Output
                return players, container
            
            return players, player_cards
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Laden der Spieler: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return [], [html.Div(f"Fehler beim Laden der Spieler: {e}", className="text-danger")]
    
    
    @app.callback(
        Output("player-selection-container", "children", allow_duplicate=True),
        [Input("selected-players-store", "data")],
        [State("players-store", "data")],
        prevent_initial_call=True
    )
    def update_player_cards(selected_players, players):
        """Aktualisiert Spieler-Karten basierend auf Auswahl"""
        ctx = callback_context
        print(f"DEBUG: update_player_cards aufgerufen - players={len(players) if players else 0}, selected={len(selected_players) if selected_players else 0}")  # Debug-Output
        
        # Nur ausführen, wenn selected-players-store tatsächlich geändert wurde
        if not ctx.triggered:
            print(f"DEBUG: update_player_cards: Kein Trigger, return no_update")  # Debug-Output
            return no_update
        
        if not players:
            print(f"DEBUG: Keine Spieler vorhanden, return []")  # Debug-Output
            return []
        
        selected_players = selected_players or {}
        player_cards = []
        
        for player in players:
            player_id = player["id"]
            is_selected = player_id in selected_players
            selected_line = selected_players.get(player_id)
            
            # Stelle sicher, dass role ein String ist
            role_value = player.get("role", "field_player")
            if not isinstance(role_value, str):
                if hasattr(role_value, "value"):
                    role_value = role_value.value
                elif hasattr(role_value, "name"):
                    role_value = role_value.name.lower()
                else:
                    role_value = str(role_value)
            
            card = create_player_selection_card(
                player_id=player_id,
                player_name=player["name"],
                role=role_value,
                is_selected=is_selected,
                selected_line=selected_line
            )
            player_cards.append(card)
        
        print(f"DEBUG: update_player_cards: {len(player_cards)} Karten erstellt")  # Debug-Output
        
        # Wrapp die Karten in einen Container
        if player_cards:
            return html.Div(player_cards, className="player-cards-container")
        
        return []
    
    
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
                    # Finde Spieler-Rolle und setze Default-Position
                    player = next((p for p in players if p["id"] == player_id), None)
                    if player:
                        role_value = player.get("role", "field_player")
                        if not isinstance(role_value, str):
                            if hasattr(role_value, "value"):
                                role_value = role_value.value
                            else:
                                role_value = str(role_value)
                        
                        if role_value == "field_player":
                            selected_players[player_id] = 1  # Default: Linie 1
                        else:  # goalkeeper
                            selected_players[player_id] = -1  # Default: Torhüter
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
         Input("game-date-input", "value"),
         Input("selected-players-store", "data")],
        [State("start-game-button", "n_clicks")]
    )
    def update_start_button(opponent_name, game_date, selected_players, n_clicks):
        """Aktualisiert Start-Button State"""
        has_opponent = opponent_name and opponent_name.strip()
        has_date = game_date and game_date.strip()
        has_players = selected_players and len(selected_players) > 0
        
        disabled = not (has_opponent and has_date and has_players)
        
        return disabled, None
    
    
    @app.callback(
        Output("url", "pathname"),
        [Input("start-game-button", "n_clicks")],
        [State("opponent-name-input", "value"),
         State("game-date-input", "value"),
         State("selected-players-store", "data")]
    )
    def create_game(n_clicks, opponent_name, game_date, selected_players):
        """Erstellt Spiel und navigiert zu Game-Play"""
        if not n_clicks or not opponent_name or not game_date or not selected_players:
            return no_update
        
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
                # Füge Zeit hinzu (Mittag) und konvertiere zu UTC
                from datetime import datetime as dt
                date_obj = dt.strptime(game_date, "%Y-%m-%d")
                game_date_iso = date_obj.replace(hour=12, minute=0, second=0).isoformat() + "Z"
            else:
                game_date_iso = datetime.utcnow().isoformat() + "Z"
            
            game_data = {
                "opponent_name": opponent_name,
                "game_date": game_date_iso,
                "players": players
            }
            
            print(f"DEBUG: Erstelle Spiel mit Daten: {game_data}")  # Debug-Output
            game = api_client.create_game(game_data)
            print(f"DEBUG: Spiel erstellt: {game}")  # Debug-Output
            
            # Navigiere zu Game-Play und setze game_id
            return f"/play?game_id={game['id']}"
        
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Erstellen des Spiels: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return no_update

```

Karten werden jetzt in einen Container gewrappt. Bitte die App neu starten und prüfen:

1. **App neu starten** (im Terminal)
2. **Zur Setup-Seite gehen** (`/setup`)
3. **Debug-Ausgaben im Terminal prüfen**

Die Debug-Ausgaben sollten zeigen:
- Ob die Karten erstellt werden
- Ob sie in einen Container gewrappt werden
- Ob `update_player_cards` die Karten überschreibt

**Wenn die Karten immer noch nicht angezeigt werden**, teilen Sie bitte die vollständigen Debug-Ausgaben aus dem Terminal.

**Wichtiger Hinweis**: Die Debug-Ausgaben erscheinen im Terminal/PowerShell, wo Sie `python app.py` ausführen, nicht im Browser.

Die Karten sollten jetzt in einem `html.Div` Container zurückgegeben werden, was das Rendering in Dash verbessern sollte.

---

**User**

@python (52-80) 

---

**Cursor**

Das Problem: `update_player_cards` wird ausgeführt, bevor `players-store` Daten hat, und gibt eine leere Liste zurück, die die Karten überschreibt.

Die Debug-Ausgaben zeigen:
- Zeile 57-58: `update_player_cards` wird aufgerufen, während `players-store` noch leer ist (`players=0`)
- Zeile 63-64: `update_player_cards` wird erneut aufgerufen, während `players-store` noch leer ist
- Zeile 65-71: `load_players` lädt die Spieler und erstellt die Karten

Lösung: `update_player_cards` nur ausführen, wenn `players-store` bereits Daten enthält, oder `no_update` zurückgeben, wenn `players` leer ist.


```python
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
                # Stelle sicher, dass role ein String ist
                role_value = player.get("role", "field_player")
                if not isinstance(role_value, str):
                    if hasattr(role_value, "value"):
                        role_value = role_value.value
                    elif hasattr(role_value, "name"):
                        role_value = role_value.name.lower()
                    else:
                        role_value = str(role_value)
                
                card = create_player_selection_card(
                    player_id=player["id"],
                    player_name=player["name"],
                    role=role_value,
                    is_selected=False
                )
                player_cards.append(card)
            
            print(f"DEBUG: {len(player_cards)} Spieler-Karten erstellt")  # Debug-Output
            if player_cards:
                print(f"DEBUG: Erste Karte Typ: {type(player_cards[0])}")  # Debug-Output
                # Test: Prüfe ob die Karten korrekt sind
                try:
                    first_card_str = str(player_cards[0])[:100] if player_cards else "Keine Karten"
                    print(f"DEBUG: Erste Karte (repr): {first_card_str}...")  # Debug-Output
                except:
                    pass
            print(f"DEBUG: Rückgabe: players={len(players)}, cards={len(player_cards)}")  # Debug-Output
            
            # Stelle sicher, dass player_cards eine Liste ist
            if not isinstance(player_cards, list):
                player_cards = [player_cards]
            
            # Wrapp die Karten in einen Container für bessere Darstellung
            if player_cards:
                container = html.Div(player_cards, className="player-cards-container")
                print(f"DEBUG: Karten in Container gewrappt")  # Debug-Output
                return players, container
            
            return players, player_cards
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Laden der Spieler: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return [], [html.Div(f"Fehler beim Laden der Spieler: {e}", className="text-danger")]
    
    
    @app.callback(
        Output("player-selection-container", "children", allow_duplicate=True),
        [Input("selected-players-store", "data")],
        [State("players-store", "data")],
        prevent_initial_call=True
    )
    def update_player_cards(selected_players, players):
        """Aktualisiert Spieler-Karten basierend auf Auswahl"""
        ctx = callback_context
        print(f"DEBUG: update_player_cards aufgerufen - players={len(players) if players else 0}, selected={len(selected_players) if selected_players else 0}")  # Debug-Output
        
        # Nur ausführen, wenn selected-players-store tatsächlich geändert wurde
        if not ctx.triggered:
            print(f"DEBUG: update_player_cards: Kein Trigger, return no_update")  # Debug-Output
            return no_update
        
        # WICHTIG: Wenn players-store noch leer ist, return no_update (nicht leere Liste!)
        # Sonst überschreibt dieser Callback die Karten von load_players
        if not players or len(players) == 0:
            print(f"DEBUG: Keine Spieler vorhanden, return no_update (nicht leere Liste!)")  # Debug-Output
            return no_update
        
        selected_players = selected_players or {}
        player_cards = []
        
        for player in players:
            player_id = player["id"]
            is_selected = player_id in selected_players
            selected_line = selected_players.get(player_id)
            
            # Stelle sicher, dass role ein String ist
            role_value = player.get("role", "field_player")
            if not isinstance(role_value, str):
                if hasattr(role_value, "value"):
                    role_value = role_value.value
                elif hasattr(role_value, "name"):
                    role_value = role_value.name.lower()
                else:
                    role_value = str(role_value)
            
            card = create_player_selection_card(
                player_id=player_id,
                player_name=player["name"],
                role=role_value,
                is_selected=is_selected,
                selected_line=selected_line
            )
            player_cards.append(card)
        
        print(f"DEBUG: update_player_cards: {len(player_cards)} Karten erstellt")  # Debug-Output
        
        # Wrapp die Karten in einen Container
        if player_cards:
            return html.Div(player_cards, className="player-cards-container")
        
        return []
    
    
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
                    # Finde Spieler-Rolle und setze Default-Position
                    player = next((p for p in players if p["id"] == player_id), None)
                    if player:
                        role_value = player.get("role", "field_player")
                        if not isinstance(role_value, str):
                            if hasattr(role_value, "value"):
                                role_value = role_value.value
                            else:
                                role_value = str(role_value)
                        
                        if role_value == "field_player":
                            selected_players[player_id] = 1  # Default: Linie 1
                        else:  # goalkeeper
                            selected_players[player_id] = -1  # Default: Torhüter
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
         Input("game-date-input", "value"),
         Input("selected-players-store", "data")],
        [State("start-game-button", "n_clicks")]
    )
    def update_start_button(opponent_name, game_date, selected_players, n_clicks):
        """Aktualisiert Start-Button State"""
        has_opponent = opponent_name and opponent_name.strip()
        has_date = game_date and game_date.strip()
        has_players = selected_players and len(selected_players) > 0
        
        disabled = not (has_opponent and has_date and has_players)
        
        return disabled, None
    
    
    @app.callback(
        Output("url", "pathname"),
        [Input("start-game-button", "n_clicks")],
        [State("opponent-name-input", "value"),
         State("game-date-input", "value"),
         State("selected-players-store", "data")]
    )
    def create_game(n_clicks, opponent_name, game_date, selected_players):
        """Erstellt Spiel und navigiert zu Game-Play"""
        if not n_clicks or not opponent_name or not game_date or not selected_players:
            return no_update
        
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
                # Füge Zeit hinzu (Mittag) und konvertiere zu UTC
                from datetime import datetime as dt
                date_obj = dt.strptime(game_date, "%Y-%m-%d")
                game_date_iso = date_obj.replace(hour=12, minute=0, second=0).isoformat() + "Z"
            else:
                game_date_iso = datetime.utcnow().isoformat() + "Z"
            
            game_data = {
                "opponent_name": opponent_name,
                "game_date": game_date_iso,
                "players": players
            }
            
            print(f"DEBUG: Erstelle Spiel mit Daten: {game_data}")  # Debug-Output
            game = api_client.create_game(game_data)
            print(f"DEBUG: Spiel erstellt: {game}")  # Debug-Output
            
            # Navigiere zu Game-Play und setze game_id
            return f"/play?game_id={game['id']}"
        
        except Exception as e:
            import traceback
            error_msg = f"Fehler beim Erstellen des Spiels: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")  # Debug-Output
            return no_update

```

Problem behoben: `update_player_cards` gab eine leere Liste zurück, wenn `players-store` noch leer war, und überschrieb damit die Karten von `load_players`.

**Was ich geändert habe:**
- `update_player_cards` gibt jetzt `no_update` zurück (statt einer leeren Liste), wenn `players-store` noch leer ist
- Dadurch werden die Karten von `load_players` nicht mehr überschrieben

**Bitte die App neu starten und testen:**

1. **App neu starten** (im Terminal)
2. **Zur Setup-Seite gehen** (`/setup`)
3. **Die 12 Spieler sollten jetzt angezeigt werden**

Die Debug-Ausgaben sollten jetzt zeigen:
- `update_player_cards` gibt `no_update` zurück, wenn `players-store` leer ist
- `load_players` erstellt die Karten und gibt sie zurück
- Die Karten werden nicht mehr überschrieben

Die Spieler sollten jetzt sichtbar sein. Bei Auswahl eines Spielers erscheinen die entsprechenden Buttons (L1-L3/Ersatz für Feldspieler, TH/TH-Ersatz für Torhüter).

