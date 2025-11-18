"""
Migration: Fügt narrative_summary Spalte zur games Tabelle hinzu
"""
import sqlite3
import os
from pathlib import Path

# Finde die Datenbank-Datei
db_path = Path(__file__).parent / "unihockey.db"
if not db_path.exists():
    # Versuche alternative Pfade
    db_path = Path(__file__).parent / "app" / "unihockey.db"
    if not db_path.exists():
        db_path = Path(__file__).parent / "unihockey_stats.db"
        if not db_path.exists():
            print(f"❌ Datenbank nicht gefunden. Erwarteter Pfad: {db_path}")
            exit(1)

print(f"📁 Datenbank gefunden: {db_path}")

# Verbinde zur Datenbank
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

try:
    # Prüfe ob Spalte bereits existiert
    cursor.execute("PRAGMA table_info(games)")
    columns = [row[1] for row in cursor.fetchall()]
    
    if "narrative_summary" in columns:
        print("✅ Spalte 'narrative_summary' existiert bereits. Keine Migration nötig.")
    else:
        print("🔄 Füge Spalte 'narrative_summary' hinzu...")
        cursor.execute("""
            ALTER TABLE games 
            ADD COLUMN narrative_summary VARCHAR(5000) NULL
        """)
        conn.commit()
        print("✅ Migration erfolgreich abgeschlossen!")
        
        # Verifiziere
        cursor.execute("PRAGMA table_info(games)")
        columns_after = [row[1] for row in cursor.fetchall()]
        if "narrative_summary" in columns_after:
            print("✅ Verifizierung erfolgreich: Spalte wurde hinzugefügt.")
        else:
            print("❌ Verifizierung fehlgeschlagen: Spalte wurde nicht hinzugefügt.")
            
except Exception as e:
    print(f"❌ Fehler bei Migration: {e}")
    import traceback
    traceback.print_exc()
    conn.rollback()
finally:
    conn.close()

