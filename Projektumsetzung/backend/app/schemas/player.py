from pydantic import BaseModel, ConfigDict
from datetime import datetime
from app.models.player import PlayerRole as PlayerRoleEnum


class PlayerBase(BaseModel):
    name: str
    role: PlayerRoleEnum


class PlayerCreate(PlayerBase):
    pass


class PlayerResponse(PlayerBase):
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

