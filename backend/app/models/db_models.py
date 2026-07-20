from sqlalchemy import Column, Integer, String, Float, JSON, DateTime, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Room(Base):
    __tablename__ = "rooms"
    
    id = Column(String, primary_key=True)  # room_id (admin_xxx или game_xxx)
    code = Column(String, index=True)      # код доступа (333 или другой)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Данные игры (храним в JSON)
    map_data = Column(JSON, default={})    # { "0,0": "grass", "1,0": "stone", ... }
    pieces = Column(JSON, default={})      # { "player1": {"q": 0, "r": 0}, ... }
    hp = Column(JSON, default={})          # { "player1": 10, "player2": 8, ... }
    music_url = Column(String, nullable=True)
    
    # Связи
    players = relationship("Player", back_populates="room", cascade="all, delete-orphan")

class Player(Base):
    __tablename__ = "players"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(String, ForeignKey("rooms.id"))
    name = Column(String)
    character_class = Column(String, nullable=True)
    hp = Column(Integer, default=10)
    max_hp = Column(Integer, default=10)
    
    # Позиция на карте
    pos_q = Column(Integer, default=0)
    pos_r = Column(Integer, default=0)
    
    room = relationship("Room", back_populates="players")

class MapTemplate(Base):
    __tablename__ = "map_templates"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True)
    description = Column(String, nullable=True)
    data = Column(JSON)  # { "0,0": "grass", ... }
    created_at = Column(DateTime, default=datetime.utcnow)

class MusicTrack(Base):
    __tablename__ = "music_tracks"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    url = Column(String)  # путь к файлу или ссылка
    room_id = Column(String, ForeignKey("rooms.id"), nullable=True)
