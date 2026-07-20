from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..database import get_db
from ..models.db_models import Room, Player
from pydantic import BaseModel
from typing import Optional, Dict, List
import json

router = APIRouter(prefix="/rooms", tags=["rooms"])

class RoomCreate(BaseModel):
    room_id: str
    code: str
    is_admin: bool = False

class RoomResponse(BaseModel):
    id: str
    code: str
    is_admin: bool
    map_data: Dict
    pieces: Dict
    hp: Dict
    music_url: Optional[str]

class PlayerCreate(BaseModel):
    room_id: str
    name: str
    character_class: Optional[str] = None
    hp: int = 10

class PlayerResponse(BaseModel):
    id: int
    name: str
    character_class: Optional[str]
    hp: int
    max_hp: int
    pos_q: int
    pos_r: int

@router.post("/create", response_model=RoomResponse)
async def create_room(room: RoomCreate, db: AsyncSession = Depends(get_db)):
    """Создать новую комнату"""
    new_room = Room(
        id=room.room_id,
        code=room.code,
        is_admin=room.is_admin,
        map_data={},
        pieces={},
        hp={}
    )
    db.add(new_room)
    await db.commit()
    await db.refresh(new_room)
    return new_room

@router.get("/{room_id}", response_model=RoomResponse)
async def get_room(room_id: str, db: AsyncSession = Depends(get_db)):
    """Получить данные комнаты"""
    result = await db.execute(select(Room).where(Room.id == room_id))
    room = result.scalar_one_or_none()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room

@router.post("/{room_id}/save_map")
async def save_map(room_id: str, map_data: Dict, db: AsyncSession = Depends(get_db)):
    """Сохранить карту комнаты"""
    result = await db.execute(select(Room).where(Room.id == room_id))
    room = result.scalar_one_or_none()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    room.map_data = map_data
    await db.commit()
    return {"status": "ok"}

@router.post("/{room_id}/players", response_model=PlayerResponse)
async def add_player(player: PlayerCreate, db: AsyncSession = Depends(get_db)):
    """Добавить игрока в комнату"""
    new_player = Player(
        room_id=player.room_id,
        name=player.name,
        character_class=player.character_class,
        hp=player.hp,
        max_hp=player.hp
    )
    db.add(new_player)
    await db.commit()
    await db.refresh(new_player)
    return new_player

@router.get("/{room_id}/players", response_model=List[PlayerResponse])
async def get_players(room_id: str, db: AsyncSession = Depends(get_db)):
    """Получить всех игроков в комнате"""
    result = await db.execute(select(Player).where(Player.room_id == room_id))
    return result.scalars().all()

@router.put("/players/{player_id}/hp")
async def update_hp(player_id: int, hp: int, db: AsyncSession = Depends(get_db)):
    """Обновить HP игрока"""
    result = await db.execute(select(Player).where(Player.id == player_id))
    player = result.scalar_one_or_none()
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    player.hp = hp
    await db.commit()
    return {"status": "ok", "hp": hp}
