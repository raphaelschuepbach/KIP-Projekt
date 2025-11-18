"""
Callbacks für Offline-Modus
"""
from dash import Input, Output, State, callback_context, html
from dash import no_update
import dash_bootstrap_components as dbc
from services.sync_manager import SyncManager
from services.local_db import LocalDB
from components.offline_indicator import create_offline_indicator
from services.api_client import api_client


sync_manager = SyncManager()


def register_offline_callbacks(app):
    """Registriert Offline-Callbacks"""
    
    @app.callback(
        Output("offline-indicator", "children"),
        [Input("update-interval", "n_intervals")]
    )
    def update_offline_indicator(n_intervals):
        """Aktualisiert Offline-Indikator"""
        try:
            try:
                api_client.health_check()
                is_online = True
            except:
                is_online = False
            
            # Starte Sync-Manager wenn online
            if is_online and not sync_manager.is_running:
                sync_manager.start()
            elif not is_online and sync_manager.is_running:
                sync_manager.stop()
            
            return create_offline_indicator(is_online)
        except Exception as e:
            # Fehler abfangen und no_update zurückgeben
            print(f"WARNUNG: Fehler in update_offline_indicator: {e}")
            return no_update
    
    
    @app.callback(
        Output("game-state-store", "data", allow_duplicate=True),
        [Input("url", "pathname")],
        [State("game-state-store", "data")],
        prevent_initial_call=True
    )
    def init_sync_manager(pathname, game_state):
        """Initialisiert Sync-Manager für aktuelles Spiel"""
        if pathname == "/play" and game_state and game_state.get("game_id"):
            game_id = game_state["game_id"]
            
            # Starte Sync-Manager
            if not sync_manager.is_running:
                sync_manager.start()
            
            # Hole initiale Events vom Server
            try:
                events = api_client.get_game_events(game_id)
                # Speichere Events lokal für Offline-Modus
                for event in events:
                    sync_manager.local_db.insert_event(event)
            except:
                pass
        
        return no_update

