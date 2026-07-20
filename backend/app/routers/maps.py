from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from ..database import get_db
from ..models.db_models import Map, Player, GameState
from pydantic import BaseModel
from typing import Optional, Dict, List
from datetime import datetime

router = APIRouter(prefix="/maps", tags=["maps"])

class MapSave(BaseModel):
    room_id: str
    name: str
    map_data: Dict

class PlayerSave(BaseModel):
    name: str
    color: str = "#e74c3c"
    hp: int = 10
    max_hp: int = 10
    pos_q: int = 0
    pos_r: int = 0

@router.post("/save")
async def save_map(map_data: MapSave, db: AsyncSession = Depends(get_db)):
    """Сохранить карту в БД"""
    result = await db.execute(
        select(Map).where(Map.room_id == map_data.room_id, Map.is_active == True)
    )
    existing = result.scalar_one_or_none()
    
    if existing:
        existing.name = map_data.name
        existing.map_data = map_data.map_data
        existing.updated_at = datetime.utcnow()
    else:
        new_map = Map(
            name=map_data.name,
            room_id=map_data.room_id,
            map_data=map_data.map_data
        )
        db.add(new_map)
    
    await db.commit()
    return {"status": "ok", "message": "Map saved"}

@router.get("/{room_id}")
async def get_map(room_id: str, db: AsyncSession = Depends(get_db)):
    """Получить карту по room_id"""
    result = await db.execute(
        select(Map).where(Map.room_id == room_id, Map.is_active == True)
    )
    map_data = result.scalar_one_or_none()
    if not map_data:
        return None
    return {
        "id": map_data.id,
        "name": map_data.name,
        "room_id": map_data.room_id,
        "map_data": map_data.map_data,
        "created_at": map_data.created_at.isoformat(),
        "is_active": map_data.is_active
    }

@router.get("/{room_id}/players")
async def get_players(room_id: str, db: AsyncSession = Depends(get_db)):
    """Получить всех игроков в комнате"""
    result = await db.execute(
        select(Player).where(Player.room_id == room_id, Player.is_active == True)
    )
    players = result.scalars().all()
    return [{
        "id": p.id,
        "name": p.name,
        "color": p.color,
        "hp": p.hp,
        "max_hp": p.max_hp,
        "pos_q": p.pos_q,
        "pos_r": p.pos_r
    } for p in players]

@router.post("/{room_id}/players")
async def save_players(room_id: str, players: List[PlayerSave], db: AsyncSession = Depends(get_db)):
    """Сохранить список игроков для комнаты"""
    await db.execute(
        delete(Player).where(Player.room_id == room_id)
    )
    
    for p in players:
        new_player = Player(
            room_id=room_id,
            name=p.name,
            color=p.color,
            hp=p.hp,
            max_hp=p.max_hp,
            pos_q=p.pos_q,
            pos_r=p.pos_r
        )
        db.add(new_player)
    
    await db.commit()
    return {"status": "ok", "message": f"{len(players)} players saved"}

@router.post("/{room_id}/music")
async def update_music(room_id: str, music_url: str, db: AsyncSession = Depends(get_db)):
    """Обновить URL музыки для комнаты"""
    result = await db.execute(
        select(GameState).where(GameState.room_id == room_id)
    )
    state = result.scalar_one_or_none()
    
    if state:
        state.music_url = music_url
    else:
        state = GameState(room_id=room_id, music_url=music_url)
        db.add(state)
    
    await db.commit()
    return {"status": "ok", "music_url": music_url}

@router.get("/list/{room_id}")
async def get_maps_list(room_id: str, db: AsyncSession = Depends(get_db)):
    """Получить список всех карт для комнаты"""
    result = await db.execute(
        select(Map).where(Map.room_id == room_id, Map.is_active == True)
    )
    maps = result.scalars().all()
    return [{
        "id": m.id,
        "name": m.name,
        "room_id": m.room_id,
        "created_at": m.created_at.isoformat(),
        "map_data": m.map_data
    } for m in maps]

@router.get("/id/{map_id}")
async def get_map_by_id(map_id: int, db: AsyncSession = Depends(get_db)):
    """Получить карту по ID"""
    result = await db.execute(
        select(Map).where(Map.id == map_id, Map.is_active == True)
    )
    map_data = result.scalar_one_or_none()
    if not map_data:
        raise HTTPException(status_code=404, detail="Map not found")
    return {
        "id": map_data.id,
        "name": map_data.name,
        "room_id": map_data.room_id,
        "map_data": map_data.map_data,
        "created_at": map_data.created_at.isoformat(),
        "is_active": map_data.is_active
    }

@router.get("/list/{room_id}")
async def get_maps_list(room_id: str, db: AsyncSession = Depends(get_db)):
    """Получить список всех карт для комнаты"""
    result = await db.execute(
        select(Map).where(Map.room_id == room_id, Map.is_active == True)
    )
    maps = result.scalars().all()
    return [{
        "id": m.id,
        "name": m.name,
        "room_id": m.room_id,
        "created_at": m.created_at.isoformat(),
        "map_data": m.map_data
    } for m in maps]
