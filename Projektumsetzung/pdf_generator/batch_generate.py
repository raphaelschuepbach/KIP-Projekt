#!/usr/bin/env python3
"""
Batch-Script für PDF-Generierung aller Spiele
"""
import sys
import os
from pathlib import Path

# Füge das aktuelle Verzeichnis zum Python-Pfad hinzu
sys.path.append(str(Path(__file__).parent))

from api_client import UnihockeyPDFAPIClient
from reportlab_generator import UnihockeyReportLabGenerator
from weasyprint_generator import UnihockeyWeasyPrintGenerator
from utils import format_date

def main():
    print("📄 Unihockey Batch PDF-Generator")
    print("=" * 40)
    
    # API-Client
    api = UnihockeyPDFAPIClient()
    
    # Alle Spiele laden
    print("📊 Lade alle Spiele...")
    games = api.get_all_games()
    
    if not games:
        print("❌ Keine Spiele gefunden")
        print("Stellen Sie sicher, dass das Backend läuft und Spiele vorhanden sind")
        return
    
    print(f"✅ {len(games)} Spiele gefunden")
    
    # Generatoren
    reportlab_generator = UnihockeyReportLabGenerator("reports/reportlab/")
    weasyprint_generator = UnihockeyWeasyPrintGenerator("reports/weasyprint/")
    
    # Verzeichnisse erstellen
    os.makedirs("reports/reportlab/", exist_ok=True)
    os.makedirs("reports/weasyprint/", exist_ok=True)
    
    success_count = 0
    error_count = 0
    
    for game in games:
        game_id = game['id']
        opponent = game.get('opponent_name', 'Unbekannt')
        
        print(f"\n📝 Verarbeite Spiel {game_id}: {opponent}")
        
        try:
            # Spiel-Details laden
            game_data = api.get_game_details(game_id)
            if not game_data:
                print(f"   ⚠️  Spiel-Details nicht verfügbar")
                continue
            
            # ReportLab PDF generieren
            try:
                reportlab_path = reportlab_generator.generate_game_report(game_data)
                print(f"   ✅ ReportLab: {os.path.basename(reportlab_path)}")
            except Exception as e:
                print(f"   ❌ ReportLab Fehler: {e}")
            
            # WeasyPrint PDF generieren
            try:
                weasyprint_path = weasyprint_generator.generate_game_report(game_data)
                print(f"   ✅ WeasyPrint: {os.path.basename(weasyprint_path)}")
            except Exception as e:
                print(f"   ❌ WeasyPrint Fehler: {e}")
            
            success_count += 1
            
        except Exception as e:
            print(f"   ❌ Fehler bei Spiel {game_id}: {e}")
            error_count += 1
    
    print(f"\n🎉 Batch-Generierung abgeschlossen!")
    print(f"   ✅ Erfolgreich: {success_count} Spiele")
    print(f"   ❌ Fehler: {error_count} Spiele")
    print(f"   📁 ReportLab PDFs: reports/reportlab/")
    print(f"   📁 WeasyPrint PDFs: reports/weasyprint/")

if __name__ == "__main__":
    main()
