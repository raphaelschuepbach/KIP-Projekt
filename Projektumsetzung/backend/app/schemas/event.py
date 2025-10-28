from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional
from ..models.event import EventType

class EventCreate(BaseModel):
    game_id: int
    player_id: Optional[int] = None
    line_number: Optional[int] = None
    event_type: EventType
    game_time: int

class EventResponse(EventCreate):
    id: int
    timestamp: datetime
    is_deleted: bool
    
    model_config = ConfigDict(from_attributes=True)
