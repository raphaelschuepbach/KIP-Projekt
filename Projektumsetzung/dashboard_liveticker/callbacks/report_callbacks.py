"""
Callbacks für Spielbericht
"""
from dash import Input, Output, State, callback_context, html
import dash_bootstrap_components as dbc
from typing import Dict, List
from services.api_client import api_client
import base64

# Optionale Imports für PDF und Vorhersagen
try:
    from services.pdf_generator import pdf_generator
except ImportError:
    pdf_generator = None

try:
    from ml.prediction_model import prediction_model
except ImportError:
    prediction_model = None

try:
    from services.chatgpt_generator import chatgpt_generator
except ImportError:
    chatgpt_generator = None


def register_report_callbacks(app):
    """Registriert Report-Callbacks"""
    
    @app.callback(
        [Output("report-game-select", "options"),
         Output("report-game-select", "value")],
        [Input("url", "pathname")]
    )
    def populate_report_game_selector(pathname):
        """Befüllt die Spiele-Auswahl - nur auf Bericht-Seite"""
        # Nur ausführen, wenn wir auf der Bericht-Seite sind
        if pathname != "/report":
            return [], None
        
        try:
            games = api_client.get_games()
            options = []
            for g in games:
                label = f"{g.get('opponent_name', 'Unbekannt')} ({g.get('status', 'unbekannt')})"
                options.append({"label": label, "value": g["id"]})
            default_value = options[0]["value"] if options else None
            return options, default_value
        except Exception:
            return [], None
    
    @app.callback(
        [Output("report-content", "children"),
         Output("pdf-download-button", "n_clicks"),
         Output("pdf-download-link", "href"),
         Output("pdf-download-trigger", "data")],
        [Input("url", "pathname"),
         Input("report-game-select", "value"),
         Input("pdf-download-button", "n_clicks")],
        [State("pdf-download-link", "href")]
    )
    def update_report(pathname, game_id, download_clicks, current_href):
        """Aktualisiert Spielbericht - nur auf Bericht-Seite"""
        from dash import no_update
        
        # Nur ausführen, wenn wir auf der Bericht-Seite sind
        if pathname != "/report":
            return html.Div(), 0, "", no_update
        
        if not game_id:
            return html.Div("Kein Spiel ausgewählt"), 0, "", no_update
        
        try:
            # Hole Spiel-Daten
            game = api_client.get_game(game_id)
            events = api_client.get_game_events(game_id)
            statistics = api_client.get_statistics(game_id)
            
            # KI-Vorhersagen (falls verfügbar)
            predictions = {}
            if prediction_model:
                try:
                    game_data = {"current_time": 0, "status": game.get("status", "finished")}
                    predictions = prediction_model.predict(game_data, events)
                except:
                    predictions = {}
            
            # Prüfe ob bereits eine gespeicherte Zusammenfassung existiert
            narrative_text = game.get("narrative_summary")
            
            # Falls keine gespeicherte Zusammenfassung existiert, generiere eine neue
            if not narrative_text:
                # Hole Spieler-Namen für Zusammenfassung
                game_players = game.get("players", []) or game.get("game_players", [])
                player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
                player_names = {}
                for player_id in player_ids_set:
                    try:
                        player = api_client.get_player(player_id)
                        player_names[player_id] = player.get("name", f"Spieler {player_id}")
                    except:
                        player_names[player_id] = f"Spieler {player_id}"
                
                # Generiere narrativen Text (mit ChatGPT falls verfügbar, sonst Standard)
                base_narrative = generate_narrative_report(game, events, statistics, player_names)
                
                # Versuche ChatGPT-Generierung (falls aktiviert)
                narrative_text = base_narrative
                if chatgpt_generator and chatgpt_generator.enabled:
                    try:
                        chatgpt_text = chatgpt_generator.generate_narrative(
                            game, events, statistics, player_names, base_narrative
                        )
                        if chatgpt_text:
                            narrative_text = chatgpt_text
                    except Exception as e:
                        print(f"ChatGPT-Generierung fehlgeschlagen, verwende Standard-Text: {e}")
                        narrative_text = base_narrative
                
                # Speichere die generierte Zusammenfassung (nur wenn Spiel beendet ist)
                if game.get("status") == "finished":
                    try:
                        api_client.save_narrative_summary(game_id, narrative_text)
                        print(f"DEBUG: Spielzusammenfassung für Spiel {game_id} generiert und gespeichert")
                    except Exception as e:
                        print(f"WARNUNG: Fehler beim Speichern der Zusammenfassung: {e}")
            
            # Generiere Report-Inhalt (mit dem generierten Text)
            content = create_report_content(game, events, statistics, predictions, narrative_text)
            
            # PDF generieren bei Download-Click (falls verfügbar)
            download_href = ""
            trigger_download = False
            if download_clicks and download_clicks > 0 and pdf_generator:
                try:
                    pdf_bytes = pdf_generator.generate_game_report(
                        game, events, statistics, predictions, narrative_text
                    )
                    pdf_base64 = base64.b64encode(pdf_bytes).decode()
                    download_href = f"data:application/pdf;base64,{pdf_base64}"
                    trigger_download = True
                except Exception as pdf_error:
                    print(f"PDF-Generierung fehlgeschlagen: {pdf_error}")
                    import traceback
                    traceback.print_exc()
            
            return content, download_clicks or 0, download_href, (download_clicks if trigger_download else no_update)
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return html.Div(f"Fehler: {e}", className="text-danger"), 0, "", no_update
    
    # Client-Side Callback für automatischen Download
    app.clientside_callback(
        """
        function(href, trigger) {
            if (href && href !== "" && trigger) {
                // Erstelle temporäres Link-Element und klicke es
                const link = document.getElementById('pdf-download-link');
                if (link) {
                    link.click();
                }
            }
            return window.dash_clientside.no_update;
        }
        """,
        Output("pdf-download-link", "download"),  # Dummy Output, wird nicht verwendet
        [Input("pdf-download-link", "href"),
         Input("pdf-download-trigger", "data")],
        prevent_initial_call=True
    )


def generate_narrative_report(game: Dict, events: List[Dict], statistics: Dict, player_names: Dict) -> str:
    """Generiert textbasierte Reporter-Zusammenfassung"""
    
    # Berechne Finalstand
    own_score = 0
    opponent_score = 0
    game_players = game.get("players", []) or game.get("game_players", [])
    player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
    
    active_events = [e for e in events if not e.get("is_deleted", False)]
    active_events.sort(key=lambda x: (x.get("game_time", 0), x.get("timestamp", "")))
    
    for event in active_events:
        if event.get("event_type") == "goal":
            player_id = event.get("player_id")
            if player_id and player_id in player_ids_set:
                own_score += 1
            else:
                opponent_score += 1
    
    # Statistiken
    player_goals = statistics.get("player_goals", {}) or {}
    player_assists = statistics.get("player_assists", {}) or {}
    total_goals = sum(player_goals.values())
    total_assists = sum(player_assists.values())
    
    # Hole Spieler-Namen für alle Spieler-IDs in Statistiken
    all_stat_player_ids = set(list(player_goals.keys()) + list(player_assists.keys()))
    for player_id in all_stat_player_ids:
        if player_id not in player_names:
            try:
                player = api_client.get_player(player_id)
                player_names[player_id] = player.get("name", f"Spieler {player_id}")
            except:
                player_names[player_id] = f"Spieler {player_id}"
    
    # Finde Top-Scorer
    top_scorer = None
    max_goals = 0
    for player_id, goals in player_goals.items():
        if goals > max_goals:
            max_goals = goals
            top_scorer = player_names.get(player_id, f"Spieler {player_id}")
    
    # Analysiere Spielverlauf nach Dritteln
    first_third_goals = len([e for e in active_events if e.get("game_time", 0) < 1200 and e.get("event_type") == "goal" and e.get("player_id") in player_ids_set])
    second_third_goals = len([e for e in active_events if 1200 <= e.get("game_time", 0) < 2400 and e.get("event_type") == "goal" and e.get("player_id") in player_ids_set])
    third_third_goals = len([e for e in active_events if e.get("game_time", 0) >= 2400 and e.get("event_type") == "goal" and e.get("player_id") in player_ids_set])
    
    # Generiere narrativen Text
    narrative = f"Das Spiel gegen {game.get('opponent_name', 'den Gegner')} endete mit einem Ergebnis von {own_score}:{opponent_score} für die Wygorazzi. "
    
    if own_score > opponent_score:
        narrative += f"Ein überzeugender Sieg für das Team, der mit {total_goals} eigenen Toren errungen wurde. "
    elif own_score < opponent_score:
        narrative += f"Trotz einer Niederlage zeigte das Team mit {total_goals} Toren eine respektable Leistung. "
    else:
        narrative += f"Ein spannendes Unentschieden mit {total_goals} Toren auf beiden Seiten. "
    
    # Drittel-Analyse
    if first_third_goals > 0:
        narrative += f"Das erste Drittel begann stark mit {first_third_goals} Tor(en) für die Wygorazzi. "
    else:
        narrative += "Das erste Drittel verlief torlos für die Wygorazzi. "
    
    if second_third_goals > 0:
        narrative += f"Im zweiten Drittel konnte das Team mit {second_third_goals} weiteren Tor(en) die Führung ausbauen. "
    
    if third_third_goals > 0:
        narrative += f"Das dritte Drittel brachte nochmals {third_third_goals} Tor(e) für die Wygorazzi. "
    
    # Top-Scorer
    if top_scorer and max_goals > 0:
        narrative += f"Besonders hervorzuheben ist die Leistung von {top_scorer}, der mit {max_goals} Tor(en) der beste Torschütze des Spiels war. "
    
    # Assists
    if total_assists > 0:
        narrative += f"Insgesamt wurden {total_assists} Assists verzeichnet, was die gute Teamarbeit unterstreicht. "
    
    # Tore chronologisch
    goal_events = [e for e in active_events if e.get("event_type") == "goal" and e.get("player_id") in player_ids_set]
    if goal_events:
        narrative += "\n\nDie Tore fielen zu folgenden Zeitpunkten: "
        for i, event in enumerate(goal_events[:5], 1):  # Maximal 5 Tore detailliert
            game_time = event.get("game_time", 0)
            minutes = game_time // 60
            seconds = game_time % 60
            player_id = event.get("player_id")
            player_name = player_names.get(player_id, f"Spieler {player_id}")
            narrative += f"{i}. Tor in der {minutes}. Minute durch {player_name}. "
        if len(goal_events) > 5:
            narrative += f"Zusätzlich wurden noch {len(goal_events) - 5} weitere Tore erzielt. "
    
    return narrative


def create_report_content(game: Dict, events: List[Dict], statistics: Dict, predictions: Dict, narrative_text: str = None) -> html.Div:
    """Erstellt textbasierte Spielzusammenfassung im Reporter-Stil"""
    
    # Berechne Finalstand
    own_score = 0
    opponent_score = 0
    game_players = game.get("players", []) or game.get("game_players", [])
    player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
    
    for event in events:
        if event.get("is_deleted", False):
            continue
        if event.get("event_type") == "goal":
            player_id = event.get("player_id")
            if player_id and player_id in player_ids_set:
                own_score += 1
            else:
                opponent_score += 1
    
    # Hole Spieler-Namen
    player_names = {}
    for player_id in player_ids_set:
        try:
            player = api_client.get_player(player_id)
            player_names[player_id] = player.get("name", f"Spieler {player_id}")
        except:
            player_names[player_id] = f"Spieler {player_id}"
    
    # Generiere narrativen Text (falls nicht übergeben)
    if narrative_text is None:
        narrative_text = generate_narrative_report(game, events, statistics, player_names)
    
    # Statistiken für Tabelle
    player_goals = statistics.get("player_goals", {}) or {}
    player_assists = statistics.get("player_assists", {}) or {}
    player_penalties = statistics.get("player_penalties", {}) or {}
    player_plus_minus = statistics.get("player_plus_minus", {}) or {}
    
    # Erstelle Spieler-Statistik-Tabelle
    player_stats_rows = []
    all_player_ids = set(list(player_goals.keys()) + list(player_assists.keys()) + 
                        list(player_penalties.keys()) + list(player_plus_minus.keys()))
    
    # Stelle sicher, dass alle Spieler-Namen geladen sind
    for player_id in all_player_ids:
        if player_id not in player_names:
            try:
                player = api_client.get_player(player_id)
                player_names[player_id] = player.get("name", f"Spieler {player_id}")
            except:
                player_names[player_id] = f"Spieler {player_id}"
    
    for player_id in sorted(all_player_ids):
        player_name = player_names.get(player_id, f"Spieler {player_id}")
        goals = player_goals.get(player_id, 0)
        assists = player_assists.get(player_id, 0)
        penalties = player_penalties.get(player_id, 0)
        plus_minus = player_plus_minus.get(player_id, 0)
        player_stats_rows.append([
            player_name,
            str(goals),
            str(assists),
            str(penalties),
            f"{plus_minus:+d}" if plus_minus != 0 else "0"
        ])
    
    # Linien-Statistiken wurden entfernt - werden nicht mehr in der Zusammenfassung angezeigt
    
    return dbc.Container([
        # Textbasierte Spielzusammenfassung (Reporter-Stil)
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Spielzusammenfassung", className="bg-dark text-white"),
                    dbc.CardBody([
                        html.Div([
                            html.P(narrative_text, style={
                                "fontSize": "1.1rem",
                                "lineHeight": "1.8",
                                "textAlign": "justify",
                                "whiteSpace": "pre-wrap"
                            })
                        ])
                    ])
                ])
            ], width=12)
        ], className="mb-4"),
        
        # Spieler-Statistiken (kompakt)
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Spieler-Statistiken", className="bg-secondary text-white"),
                    dbc.CardBody([
                        dbc.Table([
                            html.Thead([
                                html.Tr([
                                    html.Th("Spieler"),
                                    html.Th("Tore"),
                                    html.Th("Assists"),
                                    html.Th("Strafen"),
                                    html.Th("+/-")
                                ])
                            ]),
                            html.Tbody([
                                html.Tr([
                                    html.Td(row[0]),
                                    html.Td(row[1], className="text-center"),
                                    html.Td(row[2], className="text-center"),
                                    html.Td(row[3], className="text-center"),
                                    html.Td(row[4], className="text-center")
                                ]) for row in player_stats_rows
                            ])
                        ], bordered=True, hover=True, responsive=True, striped=True, size="sm")
                    ])
                ])
            ], width=12)
        ], className="mb-4")
    ], fluid=True)

