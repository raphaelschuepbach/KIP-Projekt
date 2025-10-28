#!/usr/bin/env python3
"""
Haupt-Script für PDF-Generierung
"""
import sys
import os
import argparse
from pathlib import Path

# Füge das aktuelle Verzeichnis zum Python-Pfad hinzu
sys.path.append(str(Path(__file__).parent))

from api_client import UnihockeyPDFAPIClient
from reportlab_generator import UnihockeyReportLabGenerator
from weasyprint_generator import UnihockeyWeasyPrintGenerator
from utils import format_date

def main():
    parser = argparse.ArgumentParser(description='Generiert Unihockey Spielberichte als PDF')
    parser.add_argument('game_id', type=int, help='Spiel-ID für den Bericht')
    parser.add_argument('--engine', choices=['reportlab', 'weasyprint'], default='reportlab',
                       help='PDF-Engine (reportlab oder weasyprint)')
    parser.add_argument('--output', help='Ausgabe-Dateiname')
    parser.add_argument('--backend-url', default='http://localhost:8000',
                       help='Backend-URL (Standard: http://localhost:8000)')
    
    args = parser.parse_args()
    
    print("📄 Unihockey PDF-Generator")
    print("=" * 40)
    
    # API-Client
    api = UnihockeyPDFAPIClient(args.backend_url)
    
    # Spiel-Daten laden
    print(f"📊 Lade Spiel {args.game_id}...")
    game_data = api.get_game_details(args.game_id)
    
    if not game_data:
        print(f"❌ Spiel {args.game_id} nicht gefunden")
        print("Stellen Sie sicher, dass das Backend läuft und die Spiel-ID korrekt ist")
        return
    
    print(f"✅ Spiel geladen: {game_data.get('opponent_name', 'Unbekannt')}")
    print(f"   Datum: {format_date(game_data.get('game_date', ''))}")
    print(f"   Events: {len(game_data.get('events', []))}")
    
    # PDF-Generator auswählen
    if args.engine == 'reportlab':
        print("🔧 Verwende ReportLab Generator...")
        generator = UnihockeyReportLabGenerator()
    else:
        print("🔧 Verwende WeasyPrint Generator...")
        generator = UnihockeyWeasyPrintGenerator()
    
    # PDF generieren
    print("📝 Generiere PDF...")
    try:
        output_path = generator.generate_game_report(game_data, args.output)
        print(f"✅ PDF erfolgreich generiert: {output_path}")
        
        # Dateigröße anzeigen
        file_size = os.path.getsize(output_path)
        print(f"   Dateigröße: {file_size / 1024:.1f} KB")
        
    except Exception as e:
        print(f"❌ Fehler beim Generieren der PDF: {e}")
        return
    
    print("\n🎉 PDF-Generierung abgeschlossen!")

if __name__ == "__main__":
    main()
