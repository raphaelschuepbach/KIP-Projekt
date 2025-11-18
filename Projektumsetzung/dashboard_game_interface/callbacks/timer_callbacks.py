"""
Callbacks für Timer-Management
"""
from dash import Input, Output, State, callback_context, html
import dash_bootstrap_components as dbc
from dash import no_update
from utils.game_phases import get_game_phase, format_game_time, get_phase_display_name, get_phase_color
from services.api_client import api_client
# App wird in app.py importiert
# Diese Callbacks werden in app.py registriert


def create_timer_display(seconds: int, phase, is_running: bool):
    """Erstellt Timer-Display"""
    from utils.game_phases import get_phase_display_name, get_phase_color
    phase_name = get_phase_display_name(phase)
    phase_color = get_phase_color(phase)
    time_str = format_game_time(seconds)
    
    return dbc.Card([
        dbc.CardBody([
            html.H1(time_str, className="text-center mb-2", style={"fontSize": "4rem", "fontWeight": "bold"}),
            html.H3(phase_name, className="text-center mb-4", style={"fontSize": "1.5rem"}),
            html.Div([
                dbc.Badge(
                    "Läuft" if is_running else "Pausiert",
                    color="success" if is_running else "secondary",
                    className="me-2",
                    style={"fontSize": "1rem", "padding": "0.5rem 1rem"}
                )
            ], className="text-center")
        ])
    ], style={"backgroundColor": phase_color}, className="p-4")


def register_timer_callbacks(app):
    """Registriert Timer-Callbacks"""
    
    @app.callback(
        [Output("timer-interval", "disabled", allow_duplicate=True),
         Output("timer-state-store", "data", allow_duplicate=True),
         Output("timer-container", "children", allow_duplicate=True)],
        [Input("timer-interval", "n_intervals"),
         Input("timer-state-store", "data")],
        [State("url", "pathname"),
         State("game-state-store", "data"),
         State("timer-state-store", "data")],
        prevent_initial_call='initial_duplicate'
    )
    def update_timer(n_intervals, timer_state_input, pathname, game_state, timer_state_state):
        """Timer-Updates - läuft kontinuierlich wenn aktiviert"""
        try:
            ctx = callback_context
            # Verwende timer_state_input wenn vorhanden, sonst timer_state_state
            timer_state = timer_state_input if timer_state_input else (timer_state_state if timer_state_state else {"seconds": 0, "is_running": False})
            
            # Timer läuft immer, auch wenn nicht auf /play Seite
            # Nur die Anzeige ist auf /play Seite beschränkt
            display_timer = pathname == "/play"
            
            # Wenn wir nicht auf der Play-Seite sind, gib no_update für timer-container zurück
            if not display_timer:
                # Timer läuft weiter, aber Anzeige wird nicht aktualisiert
                phase = get_game_phase(timer_state.get("seconds", 0))
                disabled = not timer_state.get("is_running", False)
                return disabled, no_update, no_update
            
            game_id = game_state.get("game_id") if game_state else None
            
            # Initial render oder wenn timer-state-store geändert wurde: Zeige Timer-Display
            if not ctx.triggered:
                phase = get_game_phase(timer_state.get("seconds", 0))
                disabled = not timer_state.get("is_running", False)
                display = create_timer_display(timer_state.get("seconds", 0), phase, timer_state.get("is_running", False)) if display_timer else html.Div()
                return disabled, timer_state, display
            
            trigger_id = ctx.triggered[0]["prop_id"] if ctx.triggered else ""
            
            # Wenn timer-state-store geändert wurde (z.B. durch "Spiel starten" Button)
            if "timer-state-store" in trigger_id:
                # Timer-State wurde aktualisiert, zeige aktualisiertes Display
                phase = get_game_phase(timer_state.get("seconds", 0))
                disabled = not timer_state.get("is_running", False)
                print(f"DEBUG: Timer-State aktualisiert: seconds={timer_state.get('seconds')}, is_running={timer_state.get('is_running')}, disabled={disabled}")
                display = create_timer_display(timer_state.get("seconds", 0), phase, timer_state.get("is_running", False)) if display_timer else html.Div()
                return disabled, no_update, display
            
            # Timer-Inkrement (wenn Timer läuft und timer-interval getriggert wird)
            if "timer-interval" in trigger_id and timer_state.get("is_running", False):
                new_seconds = timer_state.get("seconds", 0) + 1
                timer_state = timer_state.copy()
                timer_state["seconds"] = new_seconds
                
                # Auto-Pause bei 20:00 (1200 Sekunden)
                if new_seconds == 1200:
                    timer_state["is_running"] = False
                    if game_id:
                        try:
                            api_client.update_game_status(game_id, "paused")
                        except:
                            pass
                
                # Sende Timer-Update alle 5 Sekunden (um nicht zu viele Nachrichten zu senden)
                if new_seconds % 5 == 0:
                    try:
                        from services.websocket_sender import websocket_sender
                        phase = get_game_phase(new_seconds)
                        phase_value = phase.value if hasattr(phase, 'value') else str(phase)
                        websocket_sender.send_timer_update(
                            game_id,
                            new_seconds,
                            phase_value,
                            timer_state["is_running"]
                        )
                    except Exception as e:
                        print(f"WARNUNG: Fehler beim Senden der Timer-Update-Nachricht: {e}")
            
                phase = get_game_phase(timer_state.get("seconds", 0))
                disabled = not timer_state.get("is_running", False)
                
                display = create_timer_display(timer_state.get("seconds", 0), phase, timer_state.get("is_running", False)) if display_timer else html.Div()
                return disabled, timer_state, display
            
            phase = get_game_phase(timer_state.get("seconds", 0))
            disabled = not timer_state.get("is_running", False)
            
            display = create_timer_display(timer_state.get("seconds", 0), phase, timer_state.get("is_running", False)) if display_timer else html.Div()
            return disabled, timer_state, display
        except Exception as e:
            # Fehler abfangen und no_update zurückgeben
            print(f"WARNUNG: Fehler in update_timer: {e}")
            return no_update, no_update, no_update
