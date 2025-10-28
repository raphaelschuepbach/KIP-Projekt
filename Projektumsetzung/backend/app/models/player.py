from sqlalchemy import Column, Integer, String, DateTime, Enum
from sqlalchemy.sql import func
from ..database import Base
import enum

class PlayerRole(str, enum.Enum):
    GOALKEEPER = "goalkeeper"
    FIELD_PLAYER = "field_player"

class Player(Base):
    __tablename__ = "players"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    role = Column(Enum(PlayerRole), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
