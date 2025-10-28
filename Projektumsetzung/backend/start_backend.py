#!/usr/bin/env python3
"""
Start-Script für das Unihockey Stats Backend
"""
import subprocess
import sys
import os
from pathlib import Path

def check_requirements():
    """Überprüft ob alle Requirements installiert sind"""
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import psycopg2
        print("✅ Alle Requirements sind installiert")
        return True
    except ImportError as e:
        print(f"❌ Fehlende Requirements: {e}")
        print("Führen Sie 'pip install -r requirements.txt' aus")
        return False

def check_env_file():
    """Überprüft ob .env Datei existiert"""
    env_path = Path(".env")
    if not env_path.exists():
        print("❌ .env Datei nicht gefunden")
        print("Erstelle .env Datei mit Standard-Werten...")
        
        env_content = """DATABASE_URL=postgresql://user:password@localhost:5432/unihockey_stats
HOST=0.0.0.0
PORT=8000
"""
        with open(".env", "w") as f:
            f.write(env_content)
        print("✅ .env Datei erstellt")
        return True
    else:
        print("✅ .env Datei gefunden")
        return True

def start_server():
    """Startet den FastAPI Server"""
    print("🚀 Starte Unihockey Stats Backend...")
    print("📡 Server läuft auf: http://localhost:8000")
    print("📚 API Dokumentation: http://localhost:8000/docs")
    print("🔌 WebSocket: ws://localhost:8000/ws/games/{game_id}")
    print("\nDrücken Sie Ctrl+C zum Beenden\n")
    
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "app.main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000", 
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n👋 Server gestoppt")

def main():
    """Hauptfunktion"""
    print("🏒 Unihockey Stats Backend Setup")
    print("=" * 40)
    
    # Wechsle ins Backend-Verzeichnis
    backend_dir = Path(__file__).parent
    os.chdir(backend_dir)
    
    if not check_requirements():
        sys.exit(1)
    
    if not check_env_file():
        sys.exit(1)
    
    start_server()

if __name__ == "__main__":
    main()
