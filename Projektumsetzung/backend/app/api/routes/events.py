from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from ...database import get_db
from ...crud.event import create_event, get_game_events, undo_latest_event, get_event_statistics
from ...schemas.event import EventCreate, EventResponse

router = APIRouter()

@router.post("/events", response_model=EventResponse)
async def create_event_endpoint(event: EventCreate, db: Session = Depends(get_db)):
    """Erstellt ein neues Event"""
    return await create_event(db, event)

@router.get("/games/{game_id}/events", response_model=List[EventResponse])
async def read_game_events(
    game_id: int, 
    include_deleted: bool = False,
    db: Session = Depends(get_db)
):
    """Gibt alle Events eines Spiels zurück"""
    return await get_game_events(db, game_id, include_deleted)

@router.post("/games/{game_id}/events/undo")
async def undo_latest_event_endpoint(game_id: int, db: Session = Depends(get_db)):
    """Macht das letzte Event rückgängig"""
    undone_event = await undo_latest_event(db, game_id)
    if not undone_event:
        raise HTTPException(status_code=404, detail="No events found to undo")
    return {"message": "Latest event undone", "undone_event_id": undone_event.id}

@router.get("/games/{game_id}/statistics", response_model=Dict[str, Any])
async def get_game_statistics(game_id: int, db: Session = Depends(get_db)):
    """Berechnet Statistiken für ein Spiel"""
    return await get_event_statistics(db, game_id)
