from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.player import Player
from ..schemas.player import PlayerCreate

async def get_all_players(db: Session) -> List[Player]:
    """Gibt alle Spieler zurück"""
    return db.query(Player).all()

async def get_player(db: Session, player_id: int) -> Optional[Player]:
    """Gibt einen Spieler nach ID zurück"""
    return db.query(Player).filter(Player.id == player_id).first()

async def create_player(db: Session, player: PlayerCreate) -> Player:
    """Erstellt einen neuen Spieler"""
    db_player = Player(name=player.name, role=player.role)
    db.add(db_player)
    db.commit()
    db.refresh(db_player)
    return db_player

async def delete_player(db: Session, player_id: int) -> bool:
    """Löscht einen Spieler (nur wenn nicht in aktiven Spielen)"""
    # Prüfe ob Spieler in aktiven Spielen verwendet wird
    from ..models.game import GamePlayer
    active_games = db.query(GamePlayer).filter(
        GamePlayer.player_id == player_id,
        GamePlayer.is_active == True
    ).count()
    
    if active_games > 0:
        return False
    
    player = db.query(Player).filter(Player.id == player_id).first()
    if player:
        db.delete(player)
        db.commit()
        return True
    return False
