"""
Initialisierungsskript: Erstellt Standard-Spieler aus dem Projektplan
"""
import asyncio
from sqlalchemy.orm import Session
from app.database import SessionLocal, create_tables
from app.models.player import Player, PlayerRole
from app import crud


def init_players():
    """Initialisiert die Spieler-Datenbank mit Standard-Spielern"""
    create_tables()
    
    db: Session = SessionLocal()
    
    try:
        # Prüfe ob bereits Spieler existieren
        existing_players = asyncio.run(crud.player.get_all_players(db))
        if existing_players:
            print(f"Bereits {len(existing_players)} Spieler vorhanden. Überspringe Initialisierung.")
            return
        
        # Spieler-Liste aus Projektplan
        players_data = [
            {"name": "D.Geissbühler", "role": PlayerRole.FIELD_PLAYER},
            {"name": "B.Lüthi", "role": PlayerRole.FIELD_PLAYER},
            {"name": "L.Leuenberger", "role": PlayerRole.FIELD_PLAYER},
            {"name": "R.Schüpbach", "role": PlayerRole.FIELD_PLAYER},
            {"name": "M.Geissbühler", "role": PlayerRole.FIELD_PLAYER},
            {"name": "C.Mühle", "role": PlayerRole.FIELD_PLAYER},
            {"name": "N.Nyffenegger", "role": PlayerRole.FIELD_PLAYER},
            {"name": "M.Nyffeler", "role": PlayerRole.FIELD_PLAYER},
            {"name": "R.Moser", "role": PlayerRole.FIELD_PLAYER},
            {"name": "T.Loosli", "role": PlayerRole.FIELD_PLAYER},
            {"name": "M.Nyffenegger", "role": PlayerRole.FIELD_PLAYER},
            {"name": "B.Jordi", "role": PlayerRole.GOALKEEPER},
            {"name": "C.Loosli", "role": PlayerRole.GOALKEEPER},
        ]
        
        created = 0
        from app.schemas.player import PlayerCreate
        for player_data in players_data:
            try:
                player_create = PlayerCreate(**player_data)
                asyncio.run(crud.player.create_player(db, player_create))
                created += 1
                print(f"✓ Spieler erstellt: {player_data['name']} ({player_data['role'].value})")
            except Exception as e:
                print(f"✗ Fehler beim Erstellen von {player_data['name']}: {e}")
        
        print(f"\n{created} Spieler erfolgreich initialisiert!")
        
    finally:
        db.close()


if __name__ == "__main__":
    init_players()

