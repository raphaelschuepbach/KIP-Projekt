from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ...database import get_db
from ...crud.game import create_game, get_game, get_all_games, update_game_status, get_game_players
from ...schemas.game import GameSetup, GameResponse, GameDetail, GamePlayerInfo
from ...schemas.player import PlayerResponse

router = APIRouter()

@router.post("/games", response_model=GameResponse)
async def create_game_endpoint(game: GameSetup, db: Session = Depends(get_db)):
    """Erstellt ein neues Spiel"""
    return await create_game(db, game)

@router.get("/games", response_model=List[GameResponse])
async def read_games(
    status: Optional[str] = Query(None, description="Filter by game status"),
    db: Session = Depends(get_db)
):
    """Gibt alle Spiele zurück, optional gefiltert nach Status"""
    return await get_all_games(db, status)

@router.get("/games/{game_id}", response_model=GameDetail)
async def read_game(game_id: int, db: Session = Depends(get_db)):
    """Gibt ein Spiel mit Details zurück"""
    game = await get_game(db, game_id)
    if game is None:
        raise HTTPException(status_code=404, detail="Game not found")
    
    # Hole GamePlayer-Einträge mit Player-Informationen
    game_players = await get_game_players(db, game_id)
    player_infos = []
    
    for gp in game_players:
        player_info = GamePlayerInfo(
            player=PlayerResponse.model_validate(gp.player),
            line_number=gp.line_number,
            is_active=gp.is_active
        )
        player_infos.append(player_info)
    
    return GameDetail(
        id=game.id,
        opponent_name=game.opponent_name,
        game_date=game.game_date,
        status=game.status,
        created_at=game.created_at,
        finished_at=game.finished_at,
        players=player_infos
    )

@router.patch("/games/{game_id}/status")
async def update_game_status_endpoint(
    game_id: int, 
    status: str, 
    db: Session = Depends(get_db)
):
    """Ändert den Status eines Spiels"""
    try:
        game = await update_game_status(db, game_id, status)
        return {"message": f"Game status updated to {status}", "game_id": game_id}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/games/{game_id}/players", response_model=List[GamePlayerInfo])
async def read_game_players(game_id: int, db: Session = Depends(get_db)):
    """Gibt die Spieler eines Spiels zurück"""
    game_players = await get_game_players(db, game_id)
    if not game_players:
        raise HTTPException(status_code=404, detail="Game not found or no players assigned")
    
    player_infos = []
    for gp in game_players:
        player_info = GamePlayerInfo(
            player=PlayerResponse.model_validate(gp.player),
            line_number=gp.line_number,
            is_active=gp.is_active
        )
        player_infos.append(player_info)
    
    return player_infos
