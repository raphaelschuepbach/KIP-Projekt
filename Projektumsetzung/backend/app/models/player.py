from sqlalchemy import Column, Integer, String, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class PlayerRole(str, enum.Enum):
    GOALKEEPER = "goalkeeper"
    FIELD_PLAYER = "field_player"


class Player(Base):
    __tablename__ = "players"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    role = Column(Enum(PlayerRole), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    game_players = relationship("GamePlayer", back_populates="player", cascade="all, delete-orphan")

