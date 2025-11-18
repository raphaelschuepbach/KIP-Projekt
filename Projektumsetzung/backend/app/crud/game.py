from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List, Optional
from app.models.game import Game, GamePlayer, GameStatus
from app.models.player import Player
from app.schemas.game import GameSetup
from datetime import datetime


async def create_game(db: Session, game_data: GameSetup) -> Game:
    """Erstellt ein neues Spiel mit Spieler-Zuordnungen"""
    game = Game(
        opponent_name=game_data.opponent_name,
        game_date=game_data.game_date,
        status=GameStatus.SETUP
    )
    db.add(game)
    db.flush()  # Holt die game.id
    
    # Erstelle GamePlayer-Einträge
    game_players = []
    for assignment in game_data.players:
        game_player = GamePlayer(
            game_id=game.id,
            player_id=assignment.player_id,
            line_number=assignment.line_number,
            is_active=True
        )
        game_players.append(game_player)
    
    db.add_all(game_players)
    db.commit()
    db.refresh(game)
    return game


async def get_game(db: Session, game_id: int) -> Optional[Game]:
    """Gibt ein Spiel mit allen GamePlayer-Einträgen zurück"""
    return db.get(Game, game_id)


async def get_all_games(db: Session, status: Optional[str] = None) -> List[Game]:
    """Gibt alle Spiele zurück, optional gefiltert nach Status"""
    query = select(Game).order_by(Game.game_date.desc())
    if status:
        query = query.where(Game.status == status)
    result = db.execute(query)
    return result.scalars().all()


async def update_game_status(db: Session, game_id: int, status: GameStatus) -> Optional[Game]:
    """Aktualisiert den Status eines Spiels"""
    game = await get_game(db, game_id)
    if not game:
        return None
    
    game.status = status
    if status == GameStatus.FINISHED:
        game.finished_at = datetime.utcnow()
    
    db.commit()
    db.refresh(game)
    return game


async def get_game_players(db: Session, game_id: int) -> List[GamePlayer]:
    """Gibt alle Spieler eines Spiels mit Linienzuordnung zurück"""
    result = db.execute(
        select(GamePlayer).where(GamePlayer.game_id == game_id)
    )
    return result.scalars().all()


async def delete_game(db: Session, game_id: int) -> bool:
    """Löscht ein einzelnes Spiel aus der Datenbank"""
    game = await get_game(db, game_id)
    if not game:
        return False
    
    # Lösche zuerst alle GamePlayer-Einträge
    game_players = await get_game_players(db, game_id)
    for gp in game_players:
        db.delete(gp)
    
    # Lösche das Spiel
    db.delete(game)
    db.commit()
    return True


async def delete_all_games(db: Session) -> int:
    """Löscht alle Spiele aus der Datenbank"""
    # Hole alle Spiele
    games = await get_all_games(db, None)
    count = len(games)
    
    # Lösche zuerst alle GamePlayer-Einträge
    for game in games:
        game_players = await get_game_players(db, game.id)
        for gp in game_players:
            db.delete(gp)
    
    # Lösche alle Spiele
    for game in games:
        db.delete(game)
    
    db.commit()
    return count


async def save_narrative_summary(db: Session, game_id: int, narrative_summary: str) -> Optional[Game]:
    """Speichert die narrative Zusammenfassung für ein Spiel"""
    game = await get_game(db, game_id)
    if not game:
        return None
    
    game.narrative_summary = narrative_summary
    db.commit()
    db.refresh(game)
    return game