"""
Callbacks für Timer-Management
"""
from dash import Input, Output, State, callback_context, html
import dash_bootstrap_components as dbc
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
    
    buttons = []
    if seconds == 0 and not is_running:
        buttons.append(dbc.Button("Start", id="timer-start-button", color="success", className="me-2"))
    elif is_running:
        buttons.append(dbc.Button("Pause", id="timer-pause-button", color="warning", className="me-2"))
    else:
        buttons.append(dbc.Button("Weiter", id="timer-resume-button", color="success", className="me-2"))
    
    return dbc.Card([
        dbc.CardBody([
            html.H1(time_str, className="text-center mb-2", style={"fontSize": "4rem"}),
            html.H3(phase_name, className="text-center mb-4"),
            html.Div(buttons, className="text-center")
        ])
    ], style={"backgroundColor": phase_color}, className="p-4")


def register_timer_callbacks(app):
    """Registriert Timer-Callbacks"""
    @app.callback(
        [Output("timer-interval", "disabled"),
         Output("timer-state-store", "data"),
         Output("timer-container", "children")],
        [Input("timer-interval", "n_intervals"),
         Input("timer-start-button", "n_clicks"),
         Input("timer-pause-button", "n_clicks"),
         Input("timer-resume-button", "n_clicks")],
        [State("timer-state-store", "data"),
         State("game-state-store", "data")]
    )
    def update_timer(n_intervals, start_clicks, pause_clicks, resume_clicks, timer_state, game_state):
        """Timer-Updates"""
        ctx = callback_context
        if not ctx.triggered:
            timer_state = timer_state or {"seconds": 0, "is_running": False}
            phase = get_game_phase(timer_state["seconds"])
            return True, timer_state, create_timer_display(timer_state["seconds"], phase, False)
        
        trigger_id = ctx.triggered[0]["prop_id"]
        timer_state = timer_state or {"seconds": 0, "is_running": False}
        game_id = game_state.get("game_id") if game_state else None
        
        # Timer starten
        if "timer-start-button" in trigger_id:
            timer_state["is_running"] = True
            if game_id:
                try:
                    api_client.update_game_status(game_id, "running")
                except:
                    pass
        
        # Timer pausieren
        elif "timer-pause-button" in trigger_id:
            timer_state["is_running"] = False
            if game_id:
                try:
                    api_client.update_game_status(game_id, "paused")
                except:
                    pass
        
        # Timer fortsetzen
        elif "timer-resume-button" in trigger_id:
            timer_state["is_running"] = True
            if game_id:
                try:
                    api_client.update_game_status(game_id, "running")
                except:
                    pass
        
        # Timer-Inkrement
        elif "timer-interval" in trigger_id and timer_state["is_running"]:
            timer_state["seconds"] += 1
            
            # Auto-Pause bei 20:00
            if timer_state["seconds"] == 1200:
                timer_state["is_running"] = False
                if game_id:
                    try:
                        api_client.update_game_status(game_id, "paused")
                    except:
                        pass
        
        phase = get_game_phase(timer_state["seconds"])
        disabled = not timer_state["is_running"]
        
        return disabled, timer_state, create_timer_display(timer_state["seconds"], phase, timer_state["is_running"])

