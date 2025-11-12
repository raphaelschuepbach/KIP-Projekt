"""
Callbacks für Statistiken
"""
from dash import Input, Output, State, html, dcc
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from services.api_client import api_client


def register_statistics_callbacks(app):
    """Registriert Statistik-Callbacks"""
    
    @app.callback(
        [Output("statistics-game-select", "options"),
         Output("statistics-game-select", "value")],
        [Input("url", "pathname")]
    )
    def populate_game_selector(pathname):
        """Befüllt die Spiele-Auswahl inkl. 'Alle Spiele' - nur auf Statistik-Seite"""
        # Nur ausführen, wenn wir auf der Statistik-Seite sind
        if pathname != "/statistics":
            return [], None
        
        try:
            games = api_client.get_games()
            options = [{"label": "Alle Spiele", "value": "ALL"}]
            for g in games:
                label = f"{g.get('opponent_name', 'Unbekannt')} ({g.get('status', 'unbekannt')})"
                options.append({"label": label, "value": g["id"]})
            default_value = "ALL" if options else None
            return options, default_value
        except Exception:
            return [{"label": "Alle Spiele", "value": "ALL"}], "ALL"

    @app.callback(
        Output("statistics-charts-container", "children"),
        [Input("url", "pathname"),
         Input("statistics-game-select", "value"),
         Input("update-interval", "n_intervals")]
    )
    def update_statistics_charts(pathname, game_id, n_intervals):
        """Aktualisiert Statistik-Grafiken - nur auf Statistik-Seite"""
        # Nur ausführen, wenn wir auf der Statistik-Seite sind
        if pathname != "/statistics":
            return html.Div()
        
        if not game_id:
            return html.Div("Kein Spiel ausgewählt")
        
        try:
            # Lade Statistiken: einzelnes Spiel oder Aggregation über alle Spiele
            if game_id == "ALL":
                aggregated = {
                    "player_goals": {},
                    "player_assists": {},
                    "player_plus_minus": {},
                    "player_penalties": {},
                    "player_bully_won": {},
                    "player_bully_lost": {},
                    "line_plus_minus": {1: 0, 2: 0, 3: 0},
                    "player_powerplay_plus": {},
                    "player_powerplay_minus": {},
                    "player_boxplay_plus": {},
                    "player_boxplay_minus": {},
                }
                for g in api_client.get_games():
                    try:
                        s = api_client.get_statistics(g["id"])
                        # Spieler-Statistiken aggregieren
                        for key in ["player_goals", "player_assists", "player_plus_minus", "player_penalties", "player_bully_won", "player_bully_lost", "player_powerplay_plus", "player_powerplay_minus", "player_boxplay_plus", "player_boxplay_minus"]:
                            data = s.get(key, {}) or {}
                            for pid, val in data.items():
                                aggregated[key][pid] = aggregated[key].get(pid, 0) + val
                        # Linien-Statistiken aggregieren
                        line_pm = s.get("line_plus_minus", {}) or {}
                        for line_num, val in line_pm.items():
                            aggregated["line_plus_minus"][line_num] = aggregated["line_plus_minus"].get(line_num, 0) + val
                    except Exception:
                        continue
                stats = aggregated
            else:
                stats = api_client.get_statistics(game_id)
            
            # Spieler-Statistiken
            player_goals = stats.get("player_goals", {})
            player_assists = stats.get("player_assists", {})
            player_plus_minus = stats.get("player_plus_minus", {})
            player_penalties = stats.get("player_penalties", {})
            player_bully_won = stats.get("player_bully_won", {})
            player_bully_lost = stats.get("player_bully_lost", {})
            line_plus_minus = stats.get("line_plus_minus", {})  # Linien-Statistik
            player_powerplay_plus = stats.get("player_powerplay_plus", {})
            player_powerplay_minus = stats.get("player_powerplay_minus", {})
            player_boxplay_plus = stats.get("player_boxplay_plus", {})
            player_boxplay_minus = stats.get("player_boxplay_minus", {})
            
            # Hole Spieler-Namen für alle Spieler-IDs
            player_names = {}
            if game_id != "ALL":
                try:
                    game = api_client.get_game(game_id)
                    game_players = game.get("players", []) or game.get("game_players", [])
                    player_ids_set = set()
                    for p in game_players:
                        pid = p.get("id") or p.get("player_id")
                        if pid:
                            player_ids_set.add(pid)
                    
                    # Hole Namen für alle Spieler-IDs
                    all_player_ids = set()
                    all_player_ids.update(player_goals.keys())
                    all_player_ids.update(player_assists.keys())
                    all_player_ids.update(player_plus_minus.keys())
                    all_player_ids.update(player_penalties.keys())
                    
                    for pid in all_player_ids:
                        try:
                            # Konvertiere pid zu int falls nötig
                            pid_int = int(pid) if isinstance(pid, str) and pid.isdigit() else pid
                            player = api_client.get_player(pid_int)
                            player_name = player.get("name", f"Spieler {pid_int}")
                            # Speichere sowohl als int als auch als string für Konsistenz
                            player_names[pid] = player_name
                            player_names[pid_int] = player_name
                            player_names[str(pid)] = player_name
                            player_names[str(pid_int)] = player_name
                        except:
                            player_names[pid] = f"Spieler {pid}"
                            if isinstance(pid, str) and pid.isdigit():
                                player_names[int(pid)] = f"Spieler {pid}"
                            elif isinstance(pid, int):
                                player_names[str(pid)] = f"Spieler {pid}"
                except:
                    pass
            else:
                # Für "Alle Spiele" - hole Namen für alle Spieler-IDs
                all_player_ids = set()
                for g in api_client.get_games():
                    try:
                        s = api_client.get_statistics(g["id"])
                        all_player_ids.update(s.get("player_goals", {}).keys())
                        all_player_ids.update(s.get("player_assists", {}).keys())
                        all_player_ids.update(s.get("player_plus_minus", {}).keys())
                        all_player_ids.update(s.get("player_penalties", {}).keys())
                        all_player_ids.update(s.get("player_bully_won", {}).keys())
                        all_player_ids.update(s.get("player_bully_lost", {}).keys())
                        all_player_ids.update(s.get("player_powerplay_plus", {}).keys())
                        all_player_ids.update(s.get("player_powerplay_minus", {}).keys())
                        all_player_ids.update(s.get("player_boxplay_plus", {}).keys())
                        all_player_ids.update(s.get("player_boxplay_minus", {}).keys())
                    except:
                        continue
                
                for pid in all_player_ids:
                    try:
                        # Konvertiere pid zu int falls nötig
                        pid_int = int(pid) if isinstance(pid, str) and pid.isdigit() else pid
                        player = api_client.get_player(pid_int)
                        player_name = player.get("name", f"Spieler {pid_int}")
                        # Speichere sowohl als int als auch als string für Konsistenz
                        player_names[pid] = player_name
                        player_names[pid_int] = player_name
                        player_names[str(pid)] = player_name
                        player_names[str(pid_int)] = player_name
                    except:
                        player_names[pid] = f"Spieler {pid}"
                        if isinstance(pid, str) and pid.isdigit():
                            player_names[int(pid)] = f"Spieler {pid}"
                        elif isinstance(pid, int):
                            player_names[str(pid)] = f"Spieler {pid}"
            
            charts = []
            
            # Hilfsfunktion um Spielernamen zu holen (mit Fallback)
            def get_player_name(pid):
                """Holt Spielernamen mit Fallback auf verschiedene Key-Formate"""
                # Versuche verschiedene Key-Formate
                name = player_names.get(pid)
                if name:
                    return name
                name = player_names.get(int(pid)) if isinstance(pid, str) and pid.isdigit() else None
                if name:
                    return name
                name = player_names.get(str(pid)) if isinstance(pid, int) else None
                if name:
                    return name
                # Fallback: Versuche API-Aufruf
                try:
                    pid_int = int(pid) if isinstance(pid, str) and pid.isdigit() else pid
                    player = api_client.get_player(pid_int)
                    return player.get("name", f"Spieler {pid_int}")
                except:
                    return f"Spieler {pid}"
            
            # Tore-Diagramm
            if player_goals:
                player_names_list = [get_player_name(pid) for pid in player_goals.keys()]
                fig_goals = go.Figure(data=[
                    go.Bar(x=player_names_list, y=list(player_goals.values()), name="Tore")
                ])
                fig_goals.update_layout(title="Tore pro Spieler", xaxis_title="Spieler", yaxis_title="Tore")
                charts.append(dbc.Col([
                    dcc.Graph(figure=fig_goals)
                ], width=6))
            
            # Assists-Diagramm
            if player_assists:
                player_names_list = [get_player_name(pid) for pid in player_assists.keys()]
                fig_assists = go.Figure(data=[
                    go.Bar(x=player_names_list, y=list(player_assists.values()), name="Assists")
                ])
                fig_assists.update_layout(title="Assists pro Spieler", xaxis_title="Spieler", yaxis_title="Assists")
                charts.append(dbc.Col([
                    dcc.Graph(figure=fig_assists)
                ], width=6))

            # Plus/Minus-Diagramm
            if player_plus_minus:
                player_names_list = [get_player_name(pid) for pid in player_plus_minus.keys()]
                fig_pm = go.Figure(data=[
                    go.Bar(x=player_names_list, y=list(player_plus_minus.values()), name="Plus/Minus")
                ])
                fig_pm.update_layout(title="Plus/Minus pro Spieler", xaxis_title="Spieler", yaxis_title="Differenz")
                charts.append(dbc.Col([
                    dcc.Graph(figure=fig_pm)
                ], width=6))

            # Strafen-Diagramm (falls vorhanden)
            if player_penalties:
                player_names_list = [get_player_name(pid) for pid in player_penalties.keys()]
                fig_pen = go.Figure(data=[
                    go.Bar(x=player_names_list, y=list(player_penalties.values()), name="Strafen")
                ])
                fig_pen.update_layout(title="Strafen pro Spieler", xaxis_title="Spieler", yaxis_title="Strafen")
                charts.append(dbc.Col([
                    dcc.Graph(figure=fig_pen)
                ], width=6))
            
            # Linien-Plus/Minus-Diagramm (falls vorhanden)
            if line_plus_minus:
                # Sortiere Keys als Integers (falls sie Strings sind, konvertiere sie)
                sorted_keys = sorted([int(k) if isinstance(k, (str, int)) else k for k in line_plus_minus.keys() if k is not None])
                line_labels = [f"Linie {line_num}" for line_num in sorted_keys]
                line_values = [line_plus_minus.get(line_num, 0) for line_num in sorted_keys]
                fig_line = go.Figure(data=[
                    go.Bar(x=line_labels, y=line_values, name="Plus/Minus")
                ])
                fig_line.update_layout(title="Plus/Minus pro Linie", xaxis_title="Linie", yaxis_title="Differenz")
                charts.append(dbc.Col([
                    dcc.Graph(figure=fig_line)
                ], width=6))
            
            # Bully-Quote pro Spieler
            if player_bully_won or player_bully_lost:
                # Berechne Bully-Quote für jeden Spieler
                bully_players = set()
                bully_players.update(player_bully_won.keys())
                bully_players.update(player_bully_lost.keys())
                
                bully_quotes = {}
                for pid in bully_players:
                    won = player_bully_won.get(pid, 0)
                    lost = player_bully_lost.get(pid, 0)
                    total = won + lost
                    if total > 0:
                        quote = (won / total) * 100
                        bully_quotes[pid] = quote
                
                if bully_quotes:
                    player_names_list = [get_player_name(pid) for pid in bully_quotes.keys()]
                    fig_bully = go.Figure(data=[
                        go.Bar(x=player_names_list, y=list(bully_quotes.values()), name="Bully-Quote (%)")
                    ])
                    fig_bully.update_layout(title="Bully-Quote pro Spieler", xaxis_title="Spieler", yaxis_title="Quote (%)")
                    charts.append(dbc.Col([
                        dcc.Graph(figure=fig_bully)
                    ], width=6))
            
            # Powerplay/Boxplay Quote pro Spieler
            # Berechne Quote für jeden Spieler
            pp_bp_players = set()
            pp_bp_players.update(player_powerplay_plus.keys())
            pp_bp_players.update(player_powerplay_minus.keys())
            pp_bp_players.update(player_boxplay_plus.keys())
            pp_bp_players.update(player_boxplay_minus.keys())
            
            if pp_bp_players:
                # Powerplay Quote pro Spieler
                pp_quotes = {}
                for pid in pp_bp_players:
                    pp_plus = player_powerplay_plus.get(pid, 0)
                    pp_minus = player_powerplay_minus.get(pid, 0)
                    pp_total = pp_plus + pp_minus
                    if pp_total > 0:
                        pp_quotes[pid] = (pp_plus / pp_total * 100)
                
                if pp_quotes:
                    player_names_list = [get_player_name(pid) for pid in pp_quotes.keys()]
                    fig_pp = go.Figure(data=[
                        go.Bar(x=player_names_list, y=list(pp_quotes.values()), name="Powerplay Quote (%)")
                    ])
                    fig_pp.update_layout(title="Powerplay Quote pro Spieler", xaxis_title="Spieler", yaxis_title="Quote (%)")
                    charts.append(dbc.Col([
                        dcc.Graph(figure=fig_pp)
                    ], width=6))
                
                # Boxplay Quote pro Spieler
                bp_quotes = {}
                for pid in pp_bp_players:
                    bp_plus = player_boxplay_plus.get(pid, 0)
                    bp_minus = player_boxplay_minus.get(pid, 0)
                    bp_total = bp_plus + bp_minus
                    if bp_total > 0:
                        bp_quotes[pid] = (bp_plus / bp_total * 100)
                
                if bp_quotes:
                    player_names_list = [get_player_name(pid) for pid in bp_quotes.keys()]
                    fig_bp = go.Figure(data=[
                        go.Bar(x=player_names_list, y=list(bp_quotes.values()), name="Boxplay Quote (%)")
                    ])
                    fig_bp.update_layout(title="Boxplay Quote pro Spieler", xaxis_title="Spieler", yaxis_title="Quote (%)")
                    charts.append(dbc.Col([
                        dcc.Graph(figure=fig_bp)
                    ], width=6))
            
            if not charts:
                return html.Div("Noch keine Statistiken verfügbar")
            
            return dbc.Row(charts)
            
        except Exception as e:
            return html.Div(f"Fehler: {e}", className="text-danger")


def register_all_statistics_callbacks(app):
    from callbacks.statistics_callbacks import register_statistics_callbacks
    register_statistics_callbacks(app)

