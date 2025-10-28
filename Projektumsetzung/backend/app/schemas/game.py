from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import List, Optional
from ..models.game import GameStatus
from .player import PlayerResponse

class GameCreate(BaseModel):
    opponent_name: str
    game_date: datetime

class GamePlayerAssignment(BaseModel):
    player_id: int
    line_number: Optional[int] = None

class GameSetup(BaseModel):
    opponent_name: str
    game_date: datetime
    players: List[GamePlayerAssignment]

class GameResponse(BaseModel):
    id: int
    opponent_name: str
    game_date: datetime
    status: GameStatus
    created_at: datetime
    finished_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)

class GamePlayerInfo(BaseModel):
    player: PlayerResponse
    line_number: Optional[int]
    is_active: bool

class GameDetail(GameResponse):
    players: List[GamePlayerInfo]
