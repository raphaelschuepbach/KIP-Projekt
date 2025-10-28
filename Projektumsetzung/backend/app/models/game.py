from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base
import enum

class GameStatus(str, enum.Enum):
    SETUP = "setup"
    RUNNING = "running"
    PAUSED = "paused"
    FINISHED = "finished"

class Game(Base):
    __tablename__ = "games"
    
    id = Column(Integer, primary_key=True, index=True)
    opponent_name = Column(String(100), nullable=False)
    game_date = Column(DateTime(timezone=True), nullable=False)
    status = Column(Enum(GameStatus), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    finished_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    game_players = relationship("GamePlayer", back_populates="game")
    events = relationship("Event", back_populates="game")

class GamePlayer(Base):
    __tablename__ = "game_players"
    
    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False)
    player_id = Column(Integer, ForeignKey("players.id"), nullable=False)
    line_number = Column(Integer, nullable=True)  # 1-3 für Feldspieler, null für Torhüter
    is_active = Column(Boolean, default=True)
    
    # Relationships
    game = relationship("Game", back_populates="game_players")
    player = relationship("Player")
