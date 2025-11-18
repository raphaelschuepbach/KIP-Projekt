from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class GameStatus(str, enum.Enum):
    SETUP = "setup"
    RUNNING = "running"
    PAUSED = "paused"
    FINISHED = "finished"


class Game(Base):
    __tablename__ = "games"
    
    id = Column(Integer, primary_key=True, index=True)
    opponent_name = Column(String(100), nullable=False)
    game_date = Column(DateTime, nullable=False)
    status = Column(Enum(GameStatus), default=GameStatus.SETUP, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)
    narrative_summary = Column(String(5000), nullable=True)  # Gespeicherte Spielzusammenfassung
    
    # Relationships
    game_players = relationship("GamePlayer", back_populates="game", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="game", cascade="all, delete-orphan")


class GamePlayer(Base):
    __tablename__ = "game_players"
    
    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id", ondelete="CASCADE"), nullable=False)
    player_id = Column(Integer, ForeignKey("players.id", ondelete="CASCADE"), nullable=False)
    line_number = Column(Integer, nullable=True)  # 1-3 für Feldspieler, None für Torhüter
    is_active = Column(String(10), default=True)
    
    # Relationships
    game = relationship("Game", back_populates="game_players")
    player = relationship("Player", back_populates="game_players")

