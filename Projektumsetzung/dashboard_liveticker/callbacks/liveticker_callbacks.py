"""
Liveticker-Callbacks
"""
from dash import Input, Output, State, html, callback_context, no_update
import dash_bootstrap_components as dbc
from services.api_client import api_client
from utils.event_types import get_event_display_name, get_event_color


def create_timeline_event(event, player_names, is_own_team, score_after, game_time, assist_player_name=None):
    """Erstellt Event für vertikale Timeline - nur Tore anzeigen, Assists in Klammern beim Torschützen"""
    event_type = event.get("event_type", "")
    player_id = event.get("player_id")
    
    # Format Zeit
    minutes = game_time // 60
    seconds = game_time % 60
    time_str = f"{minutes:02d}:{seconds:02d}"
    
    # Event-Display-Name
    display_name = get_event_display_name(event_type)
    event_color = get_event_color(event_type)
    
    # Gegner-Events: Nur "Tor" oder "Strafe" ohne Namen
    if not is_own_team:
        if event_type == "goal":
            display_name = "Tor"
        elif event_type == "penalty":
            display_name = "Strafe"
        else:
            return None  # Andere Events nicht anzeigen für Gegner
    
    # NUR TORE anzeigen (keine Assists separat)
    # Wenn es ein Assist ist, nicht anzeigen (nur zusammen mit Tor)
    if event_type == "assist":
        return None  # Assists werden nicht separat angezeigt
    
    # Wenn es kein Tor oder Strafe ist, nicht anzeigen
    if event_type not in ["goal", "penalty"]:
        return None
    
    # Für Tore: Hole Torschützen-Namen
    goal_player_name = None
    penalty_player_name = None
    if is_own_team:
        if event_type == "goal":
            if player_id:
                goal_player_name = player_names.get(player_id, f"{player_id}.")
        elif event_type == "penalty":
            if player_id:
                penalty_player_name = player_names.get(player_id, f"{player_id}.")
    
    # Event-Content
    event_content = [
        html.Div([
            html.Strong(f"{score_after['own']}-{score_after['opponent']}", style={"color": "#ffffff", "fontSize": "1.1rem", "marginRight": "8px"}),
            html.Span(display_name, style={"color": event_color, "fontWeight": "bold", "fontSize": "1rem"})
        ], style={"marginBottom": "4px"}),
    ]
    
    # Spieler-Name: Torschütze (Assistgeber klein in Klammern) oder Strafe-Spieler
    if is_own_team:
        if goal_player_name:
            player_name_parts = [html.Strong(goal_player_name, style={"color": "#ffffff", "fontSize": "0.95rem"})]
            if assist_player_name:
                player_name_parts.append(html.Span(f" ({assist_player_name})", style={"color": "#cccccc", "fontSize": "0.75rem"}))
            event_content.append(html.Div(player_name_parts, style={"marginTop": "4px"}))
        elif penalty_player_name:
            event_content.append(html.Div([
                html.Strong(penalty_player_name, style={"color": "#ffffff", "fontSize": "0.95rem"})
            ], style={"marginTop": "4px"}))
    
    # Event-Block mit Card
    event_block = dbc.Card([
        dbc.CardBody(event_content)
    ], className="shadow-sm", style={
        "backgroundColor": "#1a1a1a",
        "color": "#ffffff",
        "border": "none",
        "maxWidth": "280px",
        "borderRadius": "8px",
        "padding": "12px"
    })
    
    # Timestamp
    timestamp = html.Small(time_str, style={"fontSize": "0.85rem", "color": "#999999", "fontWeight": "500"})
    
    # Container für Event-Block (links oder rechts)
    if is_own_team:
        # Links: Wygorazzi
        event_container = html.Div([
            event_block,
            html.Div(timestamp, style={"marginTop": "4px", "textAlign": "left"})
        ], style={
            "width": "45%",
            "textAlign": "left",
            "marginRight": "auto"
        })
    else:
        # Rechts: Gegner
        event_container = html.Div([
            html.Div(timestamp, style={"marginBottom": "4px", "textAlign": "right"}),
            event_block
        ], style={
            "width": "45%",
            "textAlign": "right",
            "marginLeft": "auto"
        })
    
    return event_container


def register_liveticker_callbacks(app):
    """Registriert Liveticker-Callbacks"""
    
    # Callback zum Anzeigen/Verstecken der Liveticker-Komponenten
    @app.callback(
        [Output("live-game-status", "style", allow_duplicate=True),
         Output("timer-score-container", "style", allow_duplicate=True),
         Output("liveticker-timeline", "style", allow_duplicate=True),
         Output("predictions-container", "style", allow_duplicate=True)],
        [Input("url", "pathname")],
        prevent_initial_call='initial_duplicate'
    )
    def toggle_liveticker_components(pathname):
        """Zeigt/versteckt Liveticker-Komponenten basierend auf der aktuellen Seite"""
        if pathname == "/liveticker":
            return ({"display": "block"}, 
                   {"display": "block"}, 
                   {"display": "block", "position": "relative", "minHeight": "600px", "padding": "20px 0"},
                   {"display": "block"})
        else:
            return {"display": "none"}, {"display": "none"}, {"display": "none"}, {"display": "none"}
    
    @app.callback(
        [Output("live-game-status", "children", allow_duplicate=True),
         Output("liveticker-game-id-store", "data", allow_duplicate=True)],
        [Input("url", "pathname"),
         Input("update-interval", "n_intervals")],
        prevent_initial_call=True
    )
    def update_game_status(pathname, n_intervals):
        """Prüft ob ein Spiel läuft - nur auf Liveticker-Seite"""
        if pathname != "/liveticker":
            return no_update, no_update
        
        try:
            # Hole laufende Spiele
            running_games = api_client.get_games(status="running")
            
            if not running_games:
                # Kein Spiel läuft - setze game_id auf None, aber zeige keine Meldung hier
                # Die Meldung wird zentral in update_timer_and_score angezeigt
                return html.Div(), None
            
            # Es sollte nur ein Spiel gleichzeitig laufen
            game = running_games[0]
            game_id = game.get("id")
            
            return html.Div([
                html.H3("Spiel läuft", className="text-center text-success mb-4")
            ]), game_id
            
        except Exception as e:
            return html.Div(f"Fehler: {e}", className="text-danger"), None
    
    @app.callback(
        Output("timer-score-container", "children", allow_duplicate=True),
        [Input("url", "pathname"),
         Input("liveticker-game-id-store", "data"),
         Input("liveticker-timer-store", "data"),
         Input("liveticker-score-store", "data"),
         Input("update-interval", "n_intervals"),
         Input("websocket-message-trigger", "data")],
        prevent_initial_call=True
    )
    def update_timer_and_score(pathname, game_id, timer_data, score_data, n_intervals, ws_trigger):
        """Aktualisiert Timer und Spielstand"""
        if pathname != "/liveticker":
            return no_update
        
        # Wenn kein Spiel läuft, zeige zentrale "Aktuell kein Spiel" Meldung
        if not game_id:
            return html.Div([
                html.H3("Aktuell kein Spiel", className="text-center text-muted mb-4"),
                html.P("Es läuft derzeit kein Spiel. Bitte warten Sie, bis ein Spiel gestartet wird.", 
                       className="text-center text-muted")
            ])
        
        try:
            # Hole Timer-Daten vom Backend oder WebSocket
            game = api_client.get_game(game_id)
            timer_data = timer_data or {"seconds": 0, "phase": "FIRST_HALF"}
            score_data = score_data or {"own": 0, "opponent": 0}
            
            # Berechne Spielstand aus Events
            events = api_client.get_game_events(game_id)
            game_players = game.get("players", []) or game.get("game_players", [])
            player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
            
            own_score = 0
            opponent_score = 0
            
            for event in events:
                if event.get("is_deleted", False):
                    continue
                if event.get("event_type") == "goal":
                    player_id = event.get("player_id")
                    if player_id and player_id in player_ids_set:
                        own_score += 1
                    else:
                        opponent_score += 1
            
            score_data = {"own": own_score, "opponent": opponent_score}
            
            # Hole Gegner-Name
            opponent_name = game.get("opponent_name", "Unbekannt")
            
            return html.Div([
                dbc.Row([
                    dbc.Col([
                        html.H4("Wygorazzi", className="text-center mb-2", style={"fontSize": "1.5rem", "fontWeight": "bold"})
                    ], width=4),
                    dbc.Col([
                        html.H2(f"{score_data['own']} - {score_data['opponent']}", className="text-center mb-2", style={"fontSize": "3rem", "fontWeight": "bold"}),
                        html.P("Spielstand", className="text-center text-muted mb-2")
                    ], width=4),
                    dbc.Col([
                        html.H4(opponent_name, className="text-center mb-2", style={"fontSize": "1.5rem", "fontWeight": "bold"})
                    ], width=4)
                ], className="mb-4", style={"alignItems": "center"})
            ])
            
        except Exception as e:
            return html.Div(f"Fehler: {e}", className="text-danger")
    
    @app.callback(
        Output("liveticker-timeline", "children", allow_duplicate=True),
        [Input("url", "pathname"),
         Input("liveticker-game-id-store", "data"),
         Input("update-interval", "n_intervals"),
         Input("websocket-message-trigger", "data"),
         Input("liveticker-score-store", "data")],
        [State("liveticker-events-store", "data")],
        prevent_initial_call=True
    )
    def update_timeline(pathname, game_id, n_intervals, ws_trigger, score_data, current_events):
        """Aktualisiert vertikale Timeline"""
        if pathname != "/liveticker":
            return no_update
        
        # Wenn kein Spiel läuft, zeige nichts (Meldung wird zentral in update_timer_and_score angezeigt)
        if not game_id:
            return html.Div()
        
        try:
            # Hole Spiel-Daten
            game = api_client.get_game(game_id)
            game_players = game.get("players", []) or game.get("game_players", [])
            player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
            
            # Hole Spieler-Namen
            player_names = {}
            for player_id in player_ids_set:
                try:
                    player = api_client.get_player(player_id)
                    player_names[player_id] = player.get("name", f"{player_id}.")
                except:
                    player_names[player_id] = f"{player_id}."
            
            # Hole Events
            events = api_client.get_game_events(game_id)
            
            # Sortiere Events chronologisch (älteste zuerst für Timeline)
            events_sorted = sorted(events, key=lambda x: (x.get("game_time", 0), x.get("timestamp", "")))
            
            # Berechne Spielstand für jeden Event
            own_score = 0
            opponent_score = 0
            timeline_items = []
            
            # Drittel-Markierungen
            current_phase = "FIRST_HALF"
            phases_added = set()
            
            # Track bereits verwendete Assists (damit jeder Assist nur einmal verwendet wird)
            used_assists = set()  # Set von (assist_time, assist_player_id) Tupeln
            
            for event in events_sorted:
                if event.get("is_deleted", False):
                    continue
                
                event_type = event.get("event_type", "")
                player_id = event.get("player_id")
                is_own_team = player_id is not None and player_id in player_ids_set
                game_time = event.get("game_time", 0)
                
                # Update Spielstand
                if event_type == "goal":
                    if is_own_team:
                        own_score += 1
                    else:
                        opponent_score += 1
                
                score_after = {"own": own_score, "opponent": opponent_score}
                
                # Prüfe ob Drittel-Wechsel
                if game_time >= 1200 and "SECOND_HALF" not in phases_added:
                    current_phase = "SECOND_HALF"
                    phases_added.add("SECOND_HALF")
                    timeline_items.append(html.Div([
                        html.Hr(style={"borderColor": "#ddd", "margin": "20px 0"}),
                        html.P("Start 2. Drittel", className="text-center text-muted my-2", style={"fontSize": "0.9rem"})
                    ], style={"position": "relative", "width": "100%"}))
                elif game_time >= 2400 and "THIRD_HALF" not in phases_added:
                    current_phase = "THIRD_HALF"
                    phases_added.add("THIRD_HALF")
                    timeline_items.append(html.Div([
                        html.Hr(style={"borderColor": "#ddd", "margin": "20px 0"}),
                        html.P("Start 3. Drittel", className="text-center text-muted my-2", style={"fontSize": "0.9rem"})
                    ], style={"position": "relative", "width": "100%"}))
                
                # Nur Tore und Strafen anzeigen (keine Assists separat)
                if event_type not in ["goal", "penalty"]:
                    continue
                
                # Für Tore: Suche nach zugehörigem Assist
                assist_player_name = None
                if is_own_team and event_type == "goal":
                    # Suche nach zugehörigem Assist
                    # Assist muss innerhalb von ±20 Sekunden sein (vor oder nach dem Tor)
                    # Verwende den nächsten Assist, der noch nicht verwendet wurde
                    best_assist = None
                    best_assist_time_diff = 21  # Maximal 20 Sekunden Differenz
                    
                    for related_event in events_sorted:
                        if related_event.get("is_deleted", False):
                            continue
                        if related_event.get("event_type") == "assist":
                            assist_time = related_event.get("game_time", 0)
                            assist_player_id = related_event.get("player_id")
                            
                            # Prüfe ob dieser Assist bereits verwendet wurde
                            assist_key = (assist_time, assist_player_id)
                            if assist_key in used_assists:
                                continue  # Assist wurde bereits verwendet
                            
                            # Assist muss innerhalb von ±20 Sekunden sein (vor oder nach dem Tor)
                            time_diff = abs(assist_time - game_time)
                            if time_diff <= 20:
                                # Verwende den Assist, der am nächsten zum Tor ist (kleinste Differenz)
                                if time_diff < best_assist_time_diff:
                                    best_assist_time_diff = time_diff
                                    best_assist = related_event
                    
                    # Wenn ein passender Assist gefunden wurde
                    if best_assist:
                        assist_player_id = best_assist.get("player_id")
                        assist_time = best_assist.get("game_time", 0)
                        if assist_player_id:
                            assist_player_name = player_names.get(assist_player_id, f"{assist_player_id}.")
                            # Markiere Assist als verwendet
                            used_assists.add((assist_time, assist_player_id))
                
                # Erstelle Timeline-Event
                timeline_event = create_timeline_event(event, player_names, is_own_team, score_after, game_time, assist_player_name)
                # Nur wenn das Event nicht None ist (z.B. Assist wird nur mit Tor angezeigt)
                if timeline_event is not None:
                    # Versetzt anzeigen: Links und rechts nicht auf gleicher Höhe
                    # Verwende game_time um Versatz zu bestimmen
                    offset = 50  # Versatz in Pixel
                    if is_own_team:
                        # Eigenes Team links: Versatz nach oben bei geraden Sekunden
                        margin_top = f"{offset}px" if (game_time // 10) % 2 == 0 else "0px"
                    else:
                        # Gegner rechts: Versatz nach unten bei geraden Sekunden
                        margin_top = "0px" if (game_time // 10) % 2 == 0 else f"{offset}px"
                    
                    # Wrapper für Event mit Versatz
                    event_wrapper = html.Div(
                        timeline_event,
                        style={
                            "position": "relative",
                            "marginTop": margin_top,
                            "marginBottom": "30px"
                        }
                    )
                    timeline_items.append(event_wrapper)
            
            # Füge "Start 1. Drittel" am Anfang hinzu
            timeline_items.insert(0, html.Div([
                html.Hr(style={"borderColor": "#ddd", "margin": "20px 0"}),
                html.P("Start 1. Drittel", className="text-center text-muted my-2", style={"fontSize": "0.9rem"})
            ], style={"position": "relative", "width": "100%"}))
            
            # Zentrale Timeline-Linie mit versetzten Events
            # Eigenes Team links, Gegner rechts
            # Events versetzt anzeigen (nicht auf gleicher Höhe)
            
            # Erstelle Timeline-Container mit zentraler Linie
            timeline_container = html.Div([
                # Zentrale vertikale Linie
                html.Div(style={
                    "position": "absolute",
                    "left": "50%",
                    "top": "0",
                    "bottom": "0",
                    "width": "2px",
                    "backgroundColor": "#ddd",
                    "transform": "translateX(-50%)",
                    "zIndex": "1"
                }),
                # Events-Container
                html.Div(timeline_items, style={
                    "position": "relative",
                    "minHeight": "400px",
                    "padding": "20px 0",
                    "zIndex": "2"
                })
            ], style={
                "position": "relative",
                "width": "100%",
                "minHeight": "600px"
            })
            
            if not timeline_items:
                return html.Div("Noch keine Events", className="text-muted text-center")
            
            return timeline_container
            
        except Exception as e:
            import traceback
            error_msg = f"Fehler: {e}\n{traceback.format_exc()}"
            print(f"DEBUG ERROR: {error_msg}")
            return html.Div(f"Fehler: {e}", className="text-danger")


# Diese Funktion wird in app.py aufgerufen
def register_all_liveticker_callbacks(app):
    register_liveticker_callbacks(app)
