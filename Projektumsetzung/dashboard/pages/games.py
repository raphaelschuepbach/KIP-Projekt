import streamlit as st
from datetime import datetime
from api_client import UnihockeyAPIClient

def display_games():
    """Zeigt Spiele-Verwaltung an"""
    st.title("🎮 Spiele-Verwaltung")
    
    # API Client
    api = UnihockeyAPIClient()
    
    try:
        # Alle Spiele laden
        games = api.get_games()
        
        if not games:
            st.warning("Keine Spiele gefunden.")
            return
        
        # Spiele-Tabelle
        st.subheader("Alle Spiele")
        
        for game in games:
            with st.expander(f"{game['opponent_name']} - {game['game_date'][:10]} ({game['status']})"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Gegner:** {game['opponent_name']}")
                    st.write(f"**Datum:** {game['game_date']}")
                    st.write(f"**Status:** {game['status']}")
                
                with col2:
                    st.write(f"**Erstellt:** {game['created_at'][:19]}")
                    if game.get('finished_at'):
                        st.write(f"**Beendet:** {game['finished_at'][:19]}")
                    else:
                        st.write("**Beendet:** Noch nicht beendet")
                
                with col3:
                    st.write(f"**Spiel-ID:** {game['id']}")
                    
                    # Aktionen
                    if st.button(f"Details anzeigen", key=f"details_{game['id']}"):
                        st.session_state.selected_game_id = game['id']
                        st.rerun()
        
        # Spiel-Details anzeigen
        if hasattr(st.session_state, 'selected_game_id'):
            game_id = st.session_state.selected_game_id
            st.divider()
            st.subheader(f"Spiel-Details (ID: {game_id})")
            
            try:
                # Spiel-Details laden
                game_details = api.get_game(game_id)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Spiel-Informationen:**")
                    st.write(f"- Gegner: {game_details['opponent_name']}")
                    st.write(f"- Datum: {game_details['game_date']}")
                    st.write(f"- Status: {game_details['status']}")
                    st.write(f"- Erstellt: {game_details['created_at']}")
                    if game_details.get('finished_at'):
                        st.write(f"- Beendet: {game_details['finished_at']}")
                
                with col2:
                    st.write("**Spieler-Zuordnung:**")
                    if 'players' in game_details:
                        for player in game_details['players']:
                            player_info = player.get('player', {})
                            line_number = player.get('line_number')
                            is_active = player.get('is_active', False)
                            
                            line_text = f"Linie {line_number}" if line_number else "Torhüter"
                            status_text = "Aktiv" if is_active else "Inaktiv"
                            
                            st.write(f"- {player_info.get('name', 'Unbekannt')} ({line_text}) - {status_text}")
                    else:
                        st.write("Keine Spieler zugeordnet")
                
                # Events anzeigen
                st.subheader("Events")
                events = api.get_game_events(game_id)
                
                if events:
                    st.write(f"Anzahl Events: {len(events)}")
                    
                    # Event-Tabelle
                    import pandas as pd
                    event_data = []
                    for event in events:
                        event_data.append({
                            'Zeit': f"{event.get('game_time', 0) // 60:02d}:{event.get('game_time', 0) % 60:02d}",
                            'Event': event.get('event_type', ''),
                            'Spieler': event.get('player_id', ''),
                            'Linie': event.get('line_number', ''),
                            'Zeitstempel': event.get('timestamp', '')[:19]
                        })
                    
                    df = pd.DataFrame(event_data)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("Keine Events für dieses Spiel.")
                
                # Statistiken anzeigen
                st.subheader("Statistiken")
                try:
                    stats = api.get_game_statistics(game_id)
                    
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
                
            except Exception as e:
                st.error(f"Fehler beim Laden der Spiel-Details: {e}")
    
    except Exception as e:
        st.error(f"Fehler beim Laden der Spiele: {e}")

if __name__ == "__main__":
    display_games()
