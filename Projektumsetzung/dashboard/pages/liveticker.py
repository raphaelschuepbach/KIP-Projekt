import streamlit as st
import asyncio
import websockets
import json
from datetime import datetime
from api_client import UnihockeyAPIClient
from utils import format_time, format_timestamp, get_event_color, get_event_icon

def display_liveticker():
    """Zeigt den Liveticker an"""
    st.title("🏒 Liveticker")
    
    # API Client
    api = UnihockeyAPIClient()
    
    # Spiel auswählen
    try:
        games = api.get_games()
        if not games:
            st.warning("Keine Spiele gefunden. Erstellen Sie zuerst ein Spiel im Backend.")
            return
        
        game_options = {f"{game['opponent_name']} ({game['game_date'][:10]})": game['id'] for game in games}
        selected_game_name = st.selectbox("Spiel auswählen:", list(game_options.keys()))
        selected_game_id = game_options[selected_game_name]
        
        if not selected_game_id:
            return
        
        # Spiel-Details laden
        game = api.get_game(selected_game_id)
        st.subheader(f"Spiel: {game['opponent_name']}")
        st.write(f"Datum: {game['game_date']}")
        st.write(f"Status: {game['status']}")
        
        # Events laden
        events = api.get_game_events(selected_game_id)
        
        # Liveticker in zwei Spalten
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Aktuelle Events")
            if events:
                # Neueste Events zuerst
                recent_events = sorted(events, key=lambda x: x.get('timestamp', ''), reverse=True)[:10]
                
                for event in recent_events:
                    event_type = event.get('event_type', '')
                    game_time = event.get('game_time', 0)
                    player_id = event.get('player_id', '')
                    timestamp = event.get('timestamp', '')
                    
                    # Event-Info anzeigen
                    icon = get_event_icon(event_type)
                    color = get_event_color(event_type)
                    
                    st.markdown(f"""
                    <div style="
                        border-left: 4px solid {color};
                        padding: 8px;
                        margin: 4px 0;
                        background-color: {color}10;
                        border-radius: 4px;
                    ">
                        <strong>{icon} {event_type.upper()}</strong><br>
                        Zeit: {format_time(game_time)} | Spieler: {player_id}<br>
                        <small>{format_timestamp(timestamp)}</small>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("Noch keine Events erfasst.")
        
        with col2:
            st.subheader("📈 Live-Statistiken")
            try:
                stats = api.get_game_statistics(selected_game_id)
                
                if stats.get('player_statistics'):
                    st.write("**Spieler-Statistiken:**")
                    for player_id, player_stats in stats['player_statistics'].items():
                        goals = player_stats.get('goals', 0)
                        assists = player_stats.get('assists', 0)
                        plus_minus = player_stats.get('plus_minus', 0)
                        
                        st.write(f"Spieler {player_id}: {goals} Tore, {assists} Assists, {plus_minus:+d} Plus/Minus")
                
                if stats.get('line_statistics'):
                    st.write("**Linien-Statistiken:**")
                    for line, line_stats in stats['line_statistics'].items():
                        plus_minus = line_stats.get('plus_minus', 0)
                        st.write(f"Linie {line}: {plus_minus:+d} Plus/Minus")
                
                st.write(f"**Gesamt-Events:** {stats.get('total_events', 0)}")
                
            except Exception as e:
                st.error(f"Fehler beim Laden der Statistiken: {e}")
        
        # WebSocket-Verbindung für Live-Updates
        if st.button("🔄 Live-Updates aktivieren"):
            st.info("WebSocket-Verbindung wird hergestellt...")
            # TODO: WebSocket-Implementierung für echte Live-Updates
            
    except Exception as e:
        st.error(f"Fehler beim Laden der Daten: {e}")

if __name__ == "__main__":
    display_liveticker()
