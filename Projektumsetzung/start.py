"""
Start-Skript für das gesamte Unihockey-Statistik-System

Startet automatisch in separaten Terminal-Fenstern:
- Backend (FastAPI) auf Port 8000
- Spiel-Interface-Dashboard auf Port 8501
- Liveticker-Dashboard auf Port 8502
"""
import subprocess
import sys
import os
import time
from pathlib import Path

# Farben für Windows-Konsole
class Colors:
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_colored(text, color=Colors.RESET):
    """Druckt farbigen Text"""
    try:
        print(f"{color}{text}{Colors.RESET}")
    except:
        print(text)

def check_port(port):
    """Prüft ob ein Port bereits belegt ist"""
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('127.0.0.1', port))
    sock.close()
    return result == 0

def start_in_new_window(title, command, working_dir):
    """
    Startet einen Befehl in einem neuen Windows-Konsolenfenster
    
    Args:
        title: Titel des Fensters
        command: Befehl zum Ausführen (Liste von Strings)
        working_dir: Arbeitsverzeichnis
    """
    if sys.platform != "win32":
        # Linux/Mac: Verwende xterm oder ähnlich
        venv_python = Path(__file__).parent / "venv" / "bin" / "python"
        full_command = [str(venv_python)] + command
        return subprocess.Popen(
            full_command,
            cwd=str(working_dir),
            stdout=None,
            stderr=None
        )
    
    # Windows: Erstelle temporäre Batch-Datei und starte in neuem Fenster
    venv_python = Path(__file__).parent / "venv" / "Scripts" / "python.exe"
    
    if not venv_python.exists():
        print_colored(f"❌ Virtuelle Umgebung nicht gefunden in {venv_python}!", Colors.RED)
        return None
    
    # Erstelle temporäre Batch-Datei
    temp_dir = Path(__file__).parent / ".temp"
    temp_dir.mkdir(exist_ok=True)
    
    # Eindeutiger Dateiname basierend auf Titel
    safe_title = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in title)
    batch_file = temp_dir / f"start_{safe_title}.bat"
    
    # Erstelle Batch-Datei
    with open(batch_file, 'w', encoding='utf-8') as f:
        f.write('@echo off\n')
        f.write(f'title {title}\n')
        f.write(f'cd /d "{working_dir}"\n')
        python_cmd = f'"{venv_python}"'
        cmd_line = " ".join([f'"{arg}"' if " " in str(arg) else str(arg) for arg in command])
        f.write(f'{python_cmd} {cmd_line}\n')
        f.write('pause\n')  # Hält Fenster offen bei Fehler
    
    try:
        # Starte Batch-Datei in neuem Fenster
        process = subprocess.Popen(
            ["cmd", "/c", "start", title, str(batch_file)],
            cwd=str(Path(__file__).parent),
            shell=False
        )
        return process
    except Exception as e:
        print_colored(f"❌ Fehler beim Starten: {e}", Colors.RED)
        import traceback
        traceback.print_exc()
        return None

def start_backend():
    """Startet das Backend in neuem Fenster"""
    backend_dir = Path(__file__).parent / "backend"
    venv_python = Path(__file__).parent / "venv" / "Scripts" / "python.exe"
    
    if not venv_python.exists():
        print_colored("❌ Virtuelle Umgebung nicht gefunden!", Colors.RED)
        return None
    
    print_colored("🚀 Starte Backend (FastAPI) auf Port 8000 in neuem Fenster...", Colors.BLUE)
    
    # Befehl für Backend
    command = ["-m", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"]
    
    process = start_in_new_window(
        "Backend - FastAPI (Port 8000)",
        command,
        backend_dir
    )
    
    if process:
        # Warte kurz und prüfe ob Backend läuft
        time.sleep(4)
        if check_port(8000):
            print_colored("✅ Backend erfolgreich gestartet: http://localhost:8000", Colors.GREEN)
        else:
            print_colored("⚠️  Backend-Start unklar. Prüfen Sie das Backend-Fenster.", Colors.YELLOW)
        return process
    else:
        print_colored("❌ Backend konnte nicht gestartet werden.", Colors.RED)
        return None

def start_game_interface():
    """Startet das Spiel-Interface-Dashboard in neuem Fenster"""
    dashboard_dir = Path(__file__).parent / "dashboard_game_interface"
    venv_python = Path(__file__).parent / "venv" / "Scripts" / "python.exe"
    
    if not venv_python.exists():
        print_colored("❌ Virtuelle Umgebung nicht gefunden!", Colors.RED)
        return None
    
    print_colored("🚀 Starte Spiel-Interface-Dashboard auf Port 8501 in neuem Fenster...", Colors.BLUE)
    
    # Befehl für Dashboard
    command = ["app.py"]
    
    process = start_in_new_window(
        "Spiel-Interface Dashboard (Port 8501)",
        command,
        dashboard_dir
    )
    
    if process:
        # Warte kurz
        time.sleep(4)
        if check_port(8501):
            print_colored("✅ Spiel-Interface erfolgreich gestartet: http://localhost:8501", Colors.GREEN)
        else:
            print_colored("⚠️  Dashboard-Start unklar. Prüfen Sie das Dashboard-Fenster.", Colors.YELLOW)
        return process
    else:
        print_colored("❌ Spiel-Interface konnte nicht gestartet werden.", Colors.RED)
        return None

def start_liveticker():
    """Startet das Liveticker-Dashboard in neuem Fenster"""
    dashboard_dir = Path(__file__).parent / "dashboard_liveticker"
    venv_python = Path(__file__).parent / "venv" / "Scripts" / "python.exe"
    
    if not venv_python.exists():
        print_colored("❌ Virtuelle Umgebung nicht gefunden!", Colors.RED)
        return None
    
    print_colored("🚀 Starte Liveticker-Dashboard auf Port 8502 in neuem Fenster...", Colors.BLUE)
    
    # Befehl für Dashboard
    command = ["app.py"]
    
    process = start_in_new_window(
        "Liveticker Dashboard (Port 8502)",
        command,
        dashboard_dir
    )
    
    if process:
        # Warte kurz
        time.sleep(4)
        if check_port(8502):
            print_colored("✅ Liveticker erfolgreich gestartet: http://localhost:8502", Colors.GREEN)
        else:
            print_colored("⚠️  Dashboard-Start unklar. Prüfen Sie das Dashboard-Fenster.", Colors.YELLOW)
        return process
    else:
        print_colored("❌ Liveticker konnte nicht gestartet werden.", Colors.RED)
        return None

def main():
    """Hauptfunktion"""
    print_colored("=" * 60, Colors.BOLD)
    print_colored("🏒 Unihockey Statistik-System - Start", Colors.BOLD)
    print_colored("=" * 60, Colors.BOLD)
    print()
    
    # Prüfe Ports
    ports = {
        8000: "Backend",
        8501: "Spiel-Interface",
        8502: "Liveticker"
    }
    
    print_colored("🔍 Prüfe Ports...", Colors.BLUE)
    for port, name in ports.items():
        if check_port(port):
            print_colored(f"⚠️  Port {port} ({name}) ist bereits belegt!", Colors.YELLOW)
            response = input(f"Möchten Sie trotzdem fortfahren? (j/n): ")
            if response.lower() != 'j':
                print_colored("❌ Start abgebrochen.", Colors.RED)
                return
        else:
            print_colored(f"✅ Port {port} ({name}) ist frei", Colors.GREEN)
    
    print()
    print_colored("📝 Hinweis: Jede Komponente wird in einem separaten Terminal-Fenster gestartet.", Colors.YELLOW)
    print_colored("   Sie können den Output in jedem Fenster sehen.", Colors.YELLOW)
    print()
    
    # Starte alle Komponenten
    processes = []
    
    # 1. Backend
    backend_process = start_backend()
    if backend_process:
        processes.append(("Backend", backend_process))
    else:
        print_colored("❌ Backend konnte nicht gestartet werden. Abbrechen...", Colors.RED)
        return
    
    time.sleep(2)
    
    # 2. Spiel-Interface
    game_interface_process = start_game_interface()
    if game_interface_process:
        processes.append(("Spiel-Interface", game_interface_process))
    
    time.sleep(2)
    
    # 3. Liveticker
    liveticker_process = start_liveticker()
    if liveticker_process:
        processes.append(("Liveticker", liveticker_process))
    
    print()
    print_colored("=" * 60, Colors.BOLD)
    print_colored("✅ Alle Komponenten gestartet!", Colors.GREEN)
    print_colored("=" * 60, Colors.BOLD)
    print()
    print_colored("📊 Verfügbare Services:", Colors.BOLD)
    print_colored("   • Backend API:        http://localhost:8000", Colors.BLUE)
    print_colored("   • API Dokumentation:  http://localhost:8000/docs", Colors.BLUE)
    print_colored("   • Spiel-Interface:    http://localhost:8501", Colors.BLUE)
    print_colored("   • Liveticker:         http://localhost:8502", Colors.BLUE)
    print()
    print_colored("💡 Tipp: Schließen Sie die Terminal-Fenster um die Services zu beenden.", Colors.YELLOW)
    print_colored("   Oder drücken Sie Ctrl+C in diesem Fenster.", Colors.YELLOW)
    print()
    
    # Warte auf Benutzer-Eingabe zum Beenden
    try:
        input("Drücken Sie Enter um alle Services zu beenden (oder schließen Sie die Fenster manuell)...")
    except KeyboardInterrupt:
        pass
    
    # Beende alle Prozesse
    print()
    print_colored("🛑 Beende alle Services...", Colors.YELLOW)
    for name, process in processes:
        try:
            process.terminate()
            time.sleep(0.5)
            if process.poll() is None:
                process.kill()
            print_colored(f"   • {name} beendet", Colors.GREEN)
        except Exception as e:
            print_colored(f"   • {name}: Fehler beim Beenden ({e})", Colors.YELLOW)
    
    # Räume temporäre Batch-Dateien auf
    temp_dir = Path(__file__).parent / ".temp"
    if temp_dir.exists():
        try:
            for batch_file in temp_dir.glob("start_*.bat"):
                try:
                    batch_file.unlink()
                except:
                    pass
            print_colored("   • Temporäre Dateien aufgeräumt", Colors.GREEN)
        except:
            pass
    
    print_colored("✅ Alle Services beendet.", Colors.GREEN)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print_colored("\n🛑 Start abgebrochen.", Colors.YELLOW)
        sys.exit(0)
