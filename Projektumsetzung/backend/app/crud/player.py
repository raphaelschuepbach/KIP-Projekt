from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List, Optional
from app.models.player import Player
from app.schemas.player import PlayerCreate


async def get_all_players(db: Session) -> List[Player]:
    """Gibt alle Spieler zurück"""
    result = db.execute(select(Player).order_by(Player.name))
    return result.scalars().all()


async def get_player(db: Session, player_id: int) -> Optional[Player]:
    """Gibt einen Spieler nach ID zurück"""
    return db.get(Player, player_id)


async def create_player(db: Session, player_data: PlayerCreate) -> Player:
    """Erstellt einen neuen Spieler"""
    db_player = Player(**player_data.model_dump())
    db.add(db_player)
    db.commit()
    db.refresh(db_player)
    return db_player


async def delete_player(db: Session, player_id: int) -> bool:
    """Löscht einen Spieler (nur wenn nicht in aktiven Spielen)"""
    player = await get_player(db, player_id)
    if not player:
        return False
    
    # Prüfe ob Spieler in aktiven Spielen ist
    from app.models.game import Game, GamePlayer
    from app.models.game import GameStatus
    
    active_games = db.execute(
        select(Game).where(Game.status.in_([GameStatus.SETUP, GameStatus.RUNNING, GameStatus.PAUSED]))
    ).scalars().all()
    
    for game in active_games:
        game_player = db.execute(
            select(GamePlayer).where(
                GamePlayer.game_id == game.id,
                GamePlayer.player_id == player_id
            )
        ).scalar_one_or_none()
        if game_player:
            return False  # Spieler ist in aktivem Spiel
    
    db.delete(player)
    db.commit()
    return True

