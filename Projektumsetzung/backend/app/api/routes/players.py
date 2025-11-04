from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import crud
from app.schemas.player import PlayerCreate, PlayerResponse

router = APIRouter()


@router.get("", response_model=List[PlayerResponse])
async def get_players(db: Session = Depends(get_db)):
    """Gibt alle Spieler zurück"""
    return await crud.player.get_all_players(db)


@router.get("/{player_id}", response_model=PlayerResponse)
async def get_player(player_id: int, db: Session = Depends(get_db)):
    """Gibt einen Spieler nach ID zurück"""
    player = await crud.player.get_player(db, player_id)
    if not player:
        raise HTTPException(status_code=404, detail="Spieler nicht gefunden")
    return player


@router.post("", response_model=PlayerResponse, status_code=201)
async def create_player(player: PlayerCreate, db: Session = Depends(get_db)):
    """Erstellt einen neuen Spieler"""
    return await crud.player.create_player(db, player)


@router.delete("/{player_id}", status_code=204)
async def delete_player(player_id: int, db: Session = Depends(get_db)):
    """Löscht einen Spieler"""
    success = await crud.player.delete_player(db, player_id)
    if not success:
        raise HTTPException(status_code=404, detail="Spieler nicht gefunden oder in aktivem Spiel")

