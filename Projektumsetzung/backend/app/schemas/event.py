from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime
from app.models.event import EventType as EventTypeEnum


class EventCreate(BaseModel):
    game_id: int
    player_id: Optional[int] = None
    line_number: Optional[int] = None
    event_type: EventTypeEnum
    game_time: int  # Sekunden seit Spielstart


class EventResponse(BaseModel):
    id: int
    game_id: int
    player_id: Optional[int] = None
    line_number: Optional[int] = None
    event_type: EventTypeEnum
    game_time: int
    timestamp: datetime
    is_deleted: bool
    
    model_config = ConfigDict(from_attributes=True)

