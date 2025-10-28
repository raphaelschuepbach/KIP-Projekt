import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from api_client import UnihockeyAPIClient
from utils import create_player_stats_chart, create_line_stats_chart, create_event_timeline

def display_statistics():
    """Zeigt Statistiken und Grafiken an"""
    st.title("📊 Statistiken & Grafiken")
    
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
        
        # Statistiken laden
        stats = api.get_game_statistics(selected_game_id)
        events = api.get_game_events(selected_game_id)
        
        # Tabs für verschiedene Ansichten
        tab1, tab2, tab3, tab4 = st.tabs(["Spieler-Statistiken", "Linien-Statistiken", "Event-Timeline", "Rohdaten"])
        
        with tab1:
            st.subheader("Spieler-Statistiken")
            if stats.get('player_statistics'):
                # Balkendiagramm
                fig = create_player_stats_chart(stats)
                st.plotly_chart(fig, use_container_width=True)
                
                # Tabelle
                st.subheader("Detaillierte Spieler-Statistiken")
                player_data = []
                for player_id, player_stats in stats['player_statistics'].items():
                    player_data.append({
                        'Spieler ID': player_id,
                        'Tore': player_stats.get('goals', 0),
                        'Assists': player_stats.get('assists', 0),
                        'Plus/Minus': player_stats.get('plus_minus', 0),
                        'Bully Gewonnen': player_stats.get('bully_won', 0),
                        'Bully Verloren': player_stats.get('bully_lost', 0),
                        'Powerplay Plus': player_stats.get('powerplay_plus', 0),
                        'Powerplay Minus': player_stats.get('powerplay_minus', 0),
                        'Boxplay Plus': player_stats.get('boxplay_plus', 0),
                        'Boxplay Minus': player_stats.get('boxplay_minus', 0)
                    })
                
                if player_data:
                    import pandas as pd
                    df = pd.DataFrame(player_data)
                    st.dataframe(df, use_container_width=True)
            else:
                st.info("Keine Spieler-Statistiken verfügbar.")
        
        with tab2:
            st.subheader("Linien-Statistiken")
            if stats.get('line_statistics'):
                # Balkendiagramm
                fig = create_line_stats_chart(stats)
                st.plotly_chart(fig, use_container_width=True)
                
                # Tabelle
                st.subheader("Detaillierte Linien-Statistiken")
                line_data = []
                for line, line_stats in stats['line_statistics'].items():
                    line_data.append({
                        'Linie': line,
                        'Plus/Minus': line_stats.get('plus_minus', 0)
                    })
                
                if line_data:
                    import pandas as pd
                    df = pd.DataFrame(line_data)
                    st.dataframe(df, use_container_width=True)
            else:
                st.info("Keine Linien-Statistiken verfügbar.")
        
        with tab3:
            st.subheader("Event-Timeline")
            if events:
                fig = create_event_timeline(events)
                st.plotly_chart(fig, use_container_width=True)
                
                # Event-Liste
                st.subheader("Alle Events")
                for event in events:
                    event_type = event.get('event_type', '')
                    game_time = event.get('game_time', 0)
                    player_id = event.get('player_id', '')
                    timestamp = event.get('timestamp', '')
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.write(f"**{event_type.upper()}**")
                    with col2:
                        st.write(f"Zeit: {game_time // 60:02d}:{game_time % 60:02d}")
                    with col3:
                        st.write(f"Spieler: {player_id}")
                    with col4:
                        st.write(f"Zeitstempel: {timestamp[:19]}")
                    st.divider()
            else:
                st.info("Keine Events verfügbar.")
        
        with tab4:
            st.subheader("Rohdaten")
            st.json({
                "game": game,
                "statistics": stats,
                "events": events
            })
            
    except Exception as e:
        st.error(f"Fehler beim Laden der Daten: {e}")

if __name__ == "__main__":
    display_statistics()
