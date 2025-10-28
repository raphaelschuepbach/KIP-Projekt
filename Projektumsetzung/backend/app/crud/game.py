from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.game import Game, GamePlayer
from ..models.player import Player
from ..schemas.game import GameSetup, GamePlayerAssignment
from ..models.game import GameStatus

async def create_game(db: Session, game_data: GameSetup) -> Game:
    """
    Erstellt ein neues Spiel:
    - Game-Objekt mit opponent_name, game_date, status="setup"
    - GamePlayer-Einträge für jeden zugewiesenen Spieler mit line_number
    """
    # Erstelle Game-Objekt
    game = Game(
        opponent_name=game_data.opponent_name,
        game_date=game_data.game_date,
        status=GameStatus.SETUP
    )
    db.add(game)
    db.commit()
    db.refresh(game)
    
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
    
    return game

async def get_game(db: Session, game_id: int) -> Optional[Game]:
    """Gibt ein Spiel mit allen GamePlayer-Einträgen zurück"""
    return db.query(Game).filter(Game.id == game_id).first()

async def get_all_games(db: Session, status: Optional[str] = None) -> List[Game]:
    """Gibt alle Spiele zurück, optional gefiltert nach Status"""
    query = db.query(Game)
    if status:
        query = query.filter(Game.status == status)
    return query.order_by(Game.game_date.desc()).all()

async def update_game_status(db: Session, game_id: int, status: str) -> Game:
    """Aktualisiert den Status eines Spiels"""
    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise ValueError(f"Game with id {game_id} not found")
    
    game.status = GameStatus(status)
    db.commit()
    db.refresh(game)
    return game

async def get_game_players(db: Session, game_id: int) -> List[GamePlayer]:
    """Gibt alle Spieler eines Spiels mit Linienzuordnung zurück"""
    return db.query(GamePlayer).filter(GamePlayer.game_id == game_id).all()
