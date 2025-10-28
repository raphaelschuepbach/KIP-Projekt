from pydantic import BaseModel, ConfigDict
from datetime import datetime
from ..models.player import PlayerRole

class PlayerBase(BaseModel):
    name: str
    role: PlayerRole

class PlayerCreate(PlayerBase):
    pass

class PlayerResponse(PlayerBase):
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
