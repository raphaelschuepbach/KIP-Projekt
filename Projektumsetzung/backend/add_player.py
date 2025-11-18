"""
Skript zum Hinzufügen eines einzelnen Spielers
"""
import asyncio
import sys
import os

# Füge das Backend-Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from sqlalchemy import select
from app.database import SessionLocal, create_tables
from app.models.player import Player, PlayerRole
from app import crud
from app.schemas.player import PlayerCreate


async def add_player_async(name: str, role: PlayerRole):
    """Fügt einen Spieler hinzu, falls er noch nicht existiert (async)"""
    create_tables()
    
    db: Session = SessionLocal()
    
    try:
        # Prüfe ob Spieler bereits existiert
        existing_player = db.execute(
            select(Player).where(Player.name == name)
        ).scalar_one_or_none()
        
        if existing_player:
            print(f"Spieler '{name}' existiert bereits (ID: {existing_player.id})")
            return False
        
        # Erstelle neuen Spieler
        player_create = PlayerCreate(name=name, role=role)
        new_player = await crud.player.create_player(db, player_create)
        print(f"✓ Spieler erfolgreich hinzugefügt: {name} ({role.value}) - ID: {new_player.id}")
        return True
        
    except Exception as e:
        print(f"✗ Fehler beim Hinzufügen von {name}: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()


def add_player(name: str, role: PlayerRole):
    """Fügt einen Spieler hinzu, falls er noch nicht existiert"""
    return asyncio.run(add_player_async(name, role))


if __name__ == "__main__":
    # Füge M.Nyffenegger hinzu
    success = add_player("M.Nyffenegger", PlayerRole.FIELD_PLAYER)
    if success:
        print("\nSpieler wurde erfolgreich zur Datenbank hinzugefügt!")
    else:
        print("\nSpieler konnte nicht hinzugefügt werden (existiert möglicherweise bereits).")
        sys.exit(1)

