from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from app.database import get_db
from app import crud
from app.schemas.game import GameCreate, GameResponse, GameSetup, GameDetail, GamePlayerInfo
from app.models.game import GameStatus

router = APIRouter()


@router.post("", response_model=GameResponse, status_code=201)
async def create_game(game_setup: GameSetup, db: Session = Depends(get_db)):
    """Erstellt ein neues Spiel"""
    return await crud.game.create_game(db, game_setup)


@router.get("", response_model=List[GameResponse])
async def get_games(
    status: Optional[str] = Query(None, description="Filter nach Status"),
    db: Session = Depends(get_db)
):
    """Gibt alle Spiele zurück, optional gefiltert nach Status"""
    return await crud.game.get_all_games(db, status)


@router.get("/{game_id}", response_model=GameDetail)
async def get_game(game_id: int, db: Session = Depends(get_db)):
    """Gibt ein Spiel mit Details zurück"""
    game = await crud.game.get_game(db, game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Spiel nicht gefunden")
    
    # Hole Spieler-Informationen
    game_players = await crud.game.get_game_players(db, game_id)
    player_info = []
    for gp in game_players:
        player = await crud.player.get_player(db, gp.player_id)
        if player:
            player_info.append(GamePlayerInfo(
                player_id=player.id,
                player_name=player.name,
                line_number=gp.line_number,
                is_active=gp.is_active
            ))
    
    game_detail = GameDetail.model_validate(game)
    game_detail.players = player_info
    return game_detail


@router.patch("/{game_id}/status", response_model=GameResponse)
async def update_game_status(
    game_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    """Aktualisiert den Status eines Spiels"""
    try:
        game_status = GameStatus(status)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Ungültiger Status: {status}")
    
    game = await crud.game.update_game_status(db, game_id, game_status)
    if not game:
        raise HTTPException(status_code=404, detail="Spiel nicht gefunden")
    return game


@router.get("/{game_id}/players", response_model=List[GamePlayerInfo])
async def get_game_players(game_id: int, db: Session = Depends(get_db)):
    """Gibt alle Spieler eines Spiels zurück"""
    game_players = await crud.game.get_game_players(db, game_id)
    player_info = []
    for gp in game_players:
        player = await crud.player.get_player(db, gp.player_id)
        if player:
            player_info.append(GamePlayerInfo(
                player_id=player.id,
                player_name=player.name,
                line_number=gp.line_number,
                is_active=gp.is_active
            ))
    return player_info


@router.delete("/{game_id}", status_code=200)
async def delete_game(game_id: int, db: Session = Depends(get_db)):
    """Löscht ein einzelnes Spiel aus der Datenbank"""
    success = await crud.game.delete_game(db, game_id)
    if not success:
        raise HTTPException(status_code=404, detail="Spiel nicht gefunden")
    return {"message": f"Spiel {game_id} gelöscht", "deleted": True}


@router.delete("/all", status_code=200)
async def delete_all_games(db: Session = Depends(get_db)):
    """Löscht alle Spiele aus der Datenbank"""
    count = await crud.game.delete_all_games(db)
    return {"message": f"{count} Spiele gelöscht", "deleted_count": count}


class NarrativeSummaryRequest(BaseModel):
    narrative_summary: str


@router.put("/{game_id}/narrative-summary", response_model=GameResponse)
async def save_narrative_summary(
    game_id: int,
    request: NarrativeSummaryRequest,
    db: Session = Depends(get_db)
):
    """Speichert die narrative Zusammenfassung für ein Spiel"""
    game = await crud.game.save_narrative_summary(db, game_id, request.narrative_summary)
    if not game:
        raise HTTPException(status_code=404, detail="Spiel nicht gefunden")
    return game