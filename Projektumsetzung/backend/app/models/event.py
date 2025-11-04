from sqlalchemy import Column, Integer, String, DateTime, Boolean, Enum, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class EventType(str, enum.Enum):
    GOAL = "goal"
    ASSIST = "assist"
    PLUS = "plus"
    MINUS = "minus"
    PENALTY = "penalty"
    BULLY_WON = "bully_won"
    BULLY_LOST = "bully_lost"
    POWERPLAY_PLUS = "powerplay_plus"
    POWERPLAY_MINUS = "powerplay_minus"
    BOXPLAY_PLUS = "boxplay_plus"
    BOXPLAY_MINUS = "boxplay_minus"
    LINE_PLUS = "line_plus"
    LINE_MINUS = "line_minus"


class Event(Base):
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id", ondelete="CASCADE"), nullable=False)
    player_id = Column(Integer, ForeignKey("players.id", ondelete="SET NULL"), nullable=True)
    line_number = Column(Integer, nullable=True)
    event_type = Column(Enum(EventType), nullable=False)
    game_time = Column(Integer, nullable=False)  # Sekunden seit Spielstart
    timestamp = Column(DateTime, default=datetime.utcnow)
    is_deleted = Column(Boolean, default=False)
    
    # Relationships
    game = relationship("Game", back_populates="events")
    player = relationship("Player", foreign_keys=[player_id])

