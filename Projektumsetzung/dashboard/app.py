import streamlit as st
import requests
from api_client import UnihockeyAPIClient
from utils import format_time

# Page config
st.set_page_config(
    page_title="Unihockey Stats Dashboard",
    page_icon="🏒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .status-indicator {
        display: inline-block;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        margin-right: 8px;
    }
    .status-online {
        background-color: #4CAF50;
    }
    .status-offline {
        background-color: #F44336;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
</style>
""", unsafe_allow_html=True)

def check_backend_connection():
    """Überprüft die Backend-Verbindung"""
    try:
        api = UnihockeyAPIClient()
        health = api.get_health()
        return True, health
    except Exception as e:
        return False, str(e)

def main():
    # Header
    st.markdown('<h1 class="main-header">🏒 Unihockey Stats Dashboard</h1>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.title("Navigation")
        
        # Backend-Status
        st.subheader("Backend-Status")
        is_online, status_info = check_backend_connection()
        
        if is_online:
            st.markdown(
                f'<span class="status-indicator status-online"></span>Online',
                unsafe_allow_html=True
            )
            st.success("Backend erreichbar")
        else:
            st.markdown(
                f'<span class="status-indicator status-offline"></span>Offline',
                unsafe_allow_html=True
            )
            st.error(f"Backend nicht erreichbar: {status_info}")
        
        st.divider()
        
        # Navigation
        page = st.selectbox(
            "Seite auswählen:",
            ["Dashboard", "Liveticker", "Statistiken", "Spiele"]
        )
    
    # Hauptinhalt
    if page == "Dashboard":
        display_dashboard()
    elif page == "Liveticker":
        from pages.liveticker import display_liveticker
        display_liveticker()
    elif page == "Statistiken":
        from pages.statistics import display_statistics
        display_statistics()
    elif page == "Spiele":
        from pages.games import display_games
        display_games()

def display_dashboard():
    """Haupt-Dashboard"""
    st.title("📊 Dashboard Übersicht")
    
    # Backend-Status prüfen
    is_online, status_info = check_backend_connection()
    
    if not is_online:
        st.error(f"Backend nicht erreichbar: {status_info}")
        st.info("Stellen Sie sicher, dass das Backend läuft: `python backend/start_backend.py`")
        return
    
    try:
        api = UnihockeyAPIClient()
        
        # Metriken sammeln
        games = api.get_games()
        players = api.get_players()
        
        # Metriken anzeigen
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Gesamt Spiele",
                value=len(games),
                delta=None
            )
        
        with col2:
            running_games = len([g for g in games if g['status'] == 'running'])
            st.metric(
                label="Laufende Spiele",
                value=running_games,
                delta=None
            )
        
        with col3:
            st.metric(
                label="Registrierte Spieler",
                value=len(players),
                delta=None
            )
        
        with col4:
            total_events = 0
            for game in games:
                try:
                    events = api.get_game_events(game['id'])
                    total_events += len(events)
                except:
                    pass
            st.metric(
                label="Gesamt Events",
                value=total_events,
                delta=None
            )
        
        st.divider()
        
        # Neueste Spiele
        st.subheader("Neueste Spiele")
        if games:
            recent_games = sorted(games, key=lambda x: x['created_at'], reverse=True)[:5]
            
            for game in recent_games:
                col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
                
                with col1:
                    st.write(f"**{game['opponent_name']}**")
                
                with col2:
                    st.write(game['game_date'][:10])
                
                with col3:
                    status_color = {
                        'setup': '🟡',
                        'running': '🟢',
                        'paused': '🟠',
                        'finished': '🔴'
                    }.get(game['status'], '⚪')
                    st.write(f"{status_color} {game['status']}")
                
                with col4:
                    if st.button("Details", key=f"details_{game['id']}"):
                        st.session_state.selected_game_id = game['id']
                        st.rerun()
        else:
            st.info("Keine Spiele vorhanden.")
        
        # System-Informationen
        st.divider()
        st.subheader("System-Informationen")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Backend-Status:**")
            st.success("✅ Online")
            st.write(f"**API-Version:** {status_info.get('message', 'Unbekannt')}")
        
        with col2:
            st.write("**Verfügbare Endpoints:**")
            st.write("• REST API: `/api/*`")
            st.write("• WebSocket: `/ws/games/{id}`")
            st.write("• Health Check: `/health`")
            st.write("• Dokumentation: `/docs`")
    
    except Exception as e:
        st.error(f"Fehler beim Laden der Dashboard-Daten: {e}")

if __name__ == "__main__":
    main()
