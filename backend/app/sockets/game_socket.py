import socketio
from ..services import game_state
from ..services.hex_utils import hex_distance
from ..database import AsyncSessionLocal
from ..models.db_models import Map, Player, GameState
from sqlalchemy import select
import json

sio = socketio.AsyncServer(cors_allowed_origins='*', async_mode='asgi')
sid_to_room = {}

async def load_room_state(room_id: str):
    """Загрузить состояние комнаты из БД"""
    async with AsyncSessionLocal() as db:
        # Загружаем карту
        result = await db.execute(
            select(Map).where(Map.room_id == room_id, Map.is_active == True)
        )
        map_data = result.scalar_one_or_none()
        
        # Загружаем игроков
        result = await db.execute(
            select(Player).where(Player.room_id == room_id, Player.is_active == True)
        )
        players = result.scalars().all()
        
        # Загружаем состояние игры
        result = await db.execute(
            select(GameState).where(GameState.room_id == room_id)
        )
        game_state_data = result.scalar_one_or_none()
        
        # Сохраняем в память
        if room_id not in game_state.rooms:
            game_state.rooms[room_id] = {
                'pieces': {},
                'hp': {},
                'map_data': {},
                'music_url': None,
                'players': []
            }
        
        room = game_state.rooms[room_id]
        if map_data:
            room['map_data'] = map_data.map_data or {}
        if game_state_data:
            room['music_url'] = game_state_data.music_url
        
        # Сохраняем игроков в память (как фишки)
        for p in players:
            room['pieces'][str(p.id)] = {'q': p.pos_q, 'r': p.pos_r}
            room['hp'][str(p.id)] = p.hp
            room['players'].append({
                'id': p.id,
                'name': p.name,
                'color': p.color,
                'hp': p.hp,
                'max_hp': p.max_hp,
                'q': p.pos_q,
                'r': p.pos_r
            })
        
        return True

async def save_room_state(room_id: str):
    """Сохранить состояние комнаты в БД"""
    if room_id not in game_state.rooms:
        return
    
    room = game_state.rooms[room_id]
    
    async with AsyncSessionLocal() as db:
        # Сохраняем карту
        result = await db.execute(
            select(Map).where(Map.room_id == room_id, Map.is_active == True)
        )
        map_data = result.scalar_one_or_none()
        if map_data:
            map_data.map_data = room.get('map_data', {})
            map_data.updated_at = datetime.utcnow()
        
        # Сохраняем состояние игры
        result = await db.execute(
            select(GameState).where(GameState.room_id == room_id)
        )
        game_state_data = result.scalar_one_or_none()
        if game_state_data:
            game_state_data.music_url = room.get('music_url')
            game_state_data.updated_at = datetime.utcnow()
        
        await db.commit()

@sio.event
async def connect(sid, environ, auth):
    print(f"Client connected: {sid}")

@sio.event
async def disconnect(sid):
    if sid in sid_to_room:
        room_id = sid_to_room[sid]
        await save_room_state(room_id)
        del sid_to_room[sid]
    print(f"Client disconnected: {sid}")

@sio.event
async def join_room(sid, data):
    room_id = data.get('room_id')
    if room_id:
        sid_to_room[sid] = room_id
        await sio.enter_room(sid, room_id)
        
        if room_id not in game_state.rooms:
            await load_room_state(room_id)
        
        room = game_state.get_room(room_id)
        await sio.emit('init_state', {
            'pieces': room.get('pieces', {}),
            'hp': room.get('hp', {}),
            'map': room.get('map_data', {}),
            'music': room.get('music_url'),
            'players': room.get('players', [])
        }, to=sid)
        print(f"Socket {sid} joined room {room_id}")

@sio.event
async def move_piece(sid, data):
    room_id = sid_to_room.get(sid)
    if not room_id:
        return
    
    room = game_state.get_room(room_id)
    piece_id = data.get('piece_id')
    to_q = data.get('to_q')
    to_r = data.get('to_r')
    
    if piece_id is None or to_q is None or to_r is None:
        return
    
    current = room.get('pieces', {}).get(piece_id, {'q': 0, 'r': 0})
    from_q, from_r = current.get('q', 0), current.get('r', 0)
    
    if hex_distance(from_q, from_r, to_q, to_r) == 1:
        room['pieces'][piece_id] = {'q': to_q, 'r': to_r}
        await sio.emit('piece_moved', {
            'piece_id': piece_id,
            'from_q': from_q,
            'from_r': from_r,
            'to_q': to_q,
            'to_r': to_r
        }, room=room_id, skip_sid=sid)
        await save_room_state(room_id)

@sio.event
async def update_hp(sid, data):
    room_id = sid_to_room.get(sid)
    if not room_id:
        return
    
    room = game_state.get_room(room_id)
    player_id = data.get('player_id')
    hp_value = data.get('hp_value')
    
    if player_id is not None and hp_value is not None:
        room['hp'][str(player_id)] = hp_value
        await sio.emit('hp_updated', {
            'player_id': player_id,
            'hp_value': hp_value
        }, room=room_id)
        await save_room_state(room_id)
from datetime import datetime
