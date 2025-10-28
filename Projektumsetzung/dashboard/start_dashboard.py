#!/usr/bin/env python3
"""
Start-Script für das Unihockey Stats Dashboard
"""
import subprocess
import sys
import os
from pathlib import Path

def check_requirements():
    """Überprüft ob alle Requirements installiert sind"""
    try:
        import streamlit
        import requests
        import plotly
        import pandas
        print("✅ Alle Requirements sind installiert")
        return True
    except ImportError as e:
        print(f"❌ Fehlende Requirements: {e}")
        print("Führen Sie 'pip install -r requirements.txt' aus")
        return False

def check_backend():
    """Überprüft ob das Backend läuft"""
    try:
        import requests
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend ist erreichbar")
            return True
        else:
            print("❌ Backend antwortet nicht korrekt")
            return False
    except Exception as e:
        print(f"❌ Backend nicht erreichbar: {e}")
        print("Starten Sie das Backend mit: python backend/start_backend.py")
        return False

def start_dashboard():
    """Startet das Streamlit Dashboard"""
    print("🚀 Starte Unihockey Stats Dashboard...")
    print("📊 Dashboard läuft auf: http://localhost:8501")
    print("🔗 Backend sollte auf: http://localhost:8000 laufen")
    print("\nDrücken Sie Ctrl+C zum Beenden\n")
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.port", "8501",
            "--server.address", "0.0.0.0"
        ])
    except KeyboardInterrupt:
        print("\n👋 Dashboard gestoppt")

def main():
    """Hauptfunktion"""
    print("🏒 Unihockey Stats Dashboard Setup")
    print("=" * 40)
    
    # Wechsle ins Dashboard-Verzeichnis
    dashboard_dir = Path(__file__).parent
    os.chdir(dashboard_dir)
    
    if not check_requirements():
        sys.exit(1)
    
    if not check_backend():
        print("⚠️  Warnung: Backend nicht erreichbar. Dashboard wird trotzdem gestartet.")
    
    start_dashboard()

if __name__ == "__main__":
    main()
