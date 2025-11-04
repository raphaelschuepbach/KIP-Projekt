from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import crud
from app.schemas.event import EventCreate, EventResponse

router = APIRouter()


@router.post("", response_model=EventResponse, status_code=201)
async def create_event(event: EventCreate, db: Session = Depends(get_db)):
    """Erstellt ein neues Event"""
    # Prüfe ob Spiel existiert
    game = await crud.game.get_game(db, event.game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Spiel nicht gefunden")
    
    return await crud.event.create_event(db, event)


@router.get("/games/{game_id}/events", response_model=List[EventResponse])
async def get_game_events(game_id: int, db: Session = Depends(get_db)):
    """Gibt alle Events eines Spiels zurück"""
    return await crud.event.get_game_events(db, game_id)


@router.post("/games/{game_id}/events/undo", response_model=EventResponse)
async def undo_latest_event(game_id: int, db: Session = Depends(get_db)):
    """Macht das letzte Event rückgängig"""
    event = await crud.event.undo_latest_event(db, game_id)
    if not event:
        raise HTTPException(status_code=404, detail="Kein Event zum Rückgängigmachen gefunden")
    return event


@router.get("/games/{game_id}/statistics")
async def get_statistics(game_id: int, db: Session = Depends(get_db)):
    """Berechnet Statistiken für ein Spiel"""
    game = await crud.game.get_game(db, game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Spiel nicht gefunden")
    
    return await crud.event.get_event_statistics(db, game_id)

