from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ...database import get_db
from ...crud.player import get_all_players, get_player, create_player, delete_player
from ...schemas.player import PlayerCreate, PlayerResponse

router = APIRouter()

@router.get("/players", response_model=List[PlayerResponse])
async def read_players(db: Session = Depends(get_db)):
    """Gibt alle Spieler zurück"""
    players = await get_all_players(db)
    return players

@router.get("/players/{player_id}", response_model=PlayerResponse)
async def read_player(player_id: int, db: Session = Depends(get_db)):
    """Gibt einen Spieler nach ID zurück"""
    player = await get_player(db, player_id)
    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return player

@router.post("/players", response_model=PlayerResponse)
async def create_player_endpoint(player: PlayerCreate, db: Session = Depends(get_db)):
    """Erstellt einen neuen Spieler"""
    return await create_player(db, player)

@router.delete("/players/{player_id}")
async def delete_player_endpoint(player_id: int, db: Session = Depends(get_db)):
    """Löscht einen Spieler"""
    success = await delete_player(db, player_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot delete player - player is in active games or not found")
    return {"message": "Player deleted successfully"}
