from sqlalchemy import Column, Integer, String, Float, JSON, DateTime, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Map(Base):
    __tablename__ = "maps"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    room_id = Column(String, nullable=False, index=True)
    map_data = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)

class Player(Base):
    __tablename__ = "players"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(String, nullable=False, index=True)
    name = Column(String, nullable=False)
    color = Column(String, default="#e74c3c")
    hp = Column(Integer, default=10)
    max_hp = Column(Integer, default=10)
    pos_q = Column(Integer, default=0)
    pos_r = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class GameState(Base):
    __tablename__ = "game_state"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(String, unique=True, nullable=False, index=True)
    current_turn = Column(String, nullable=True)
    music_url = Column(String, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
