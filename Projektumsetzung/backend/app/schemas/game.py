from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime
from app.models.game import GameStatus as GameStatusEnum
from app.schemas.player import PlayerResponse


class GameCreate(BaseModel):
    opponent_name: str
    game_date: datetime


class GamePlayerAssignment(BaseModel):
    player_id: int
    line_number: Optional[int] = None  # 1-3 für Feldspieler, None für Torhüter


class GameSetup(BaseModel):
    opponent_name: str
    game_date: datetime
    players: List[GamePlayerAssignment]


class GameResponse(BaseModel):
    id: int
    opponent_name: str
    game_date: datetime
    status: GameStatusEnum
    created_at: datetime
    finished_at: Optional[datetime] = None
    narrative_summary: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class GamePlayerInfo(BaseModel):
    player_id: int
    player_name: str
    line_number: Optional[int] = None
    is_active: bool


class GameDetail(GameResponse):
    players: List[GamePlayerInfo] = []
    
    model_config = ConfigDict(from_attributes=True)

