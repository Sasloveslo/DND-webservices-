import socketio
from ..services import game_state
from ..services.hex_utils import hex_distance
from ..database import AsyncSessionLocal
from ..models.db_models import Room, Player
from sqlalchemy import select
import json

sio = socketio.AsyncServer(cors_allowed_origins='*', async_mode='asgi')
sid_to_room = {}

# Функция для загрузки состояния из БД
async def load_room_state(room_id: str):
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Room).where(Room.id == room_id))
        room = result.scalar_one_or_none()
        if room:
            # Загружаем в память
            game_state.rooms[room_id] = {
                'pieces': room.pieces or {},
                'hp': room.hp or {},
                'map_data': room.map_data or {},
                'music_url': room.music_url
            }
            return True
    return False

# Функция для сохранения состояния в БД
async def save_room_state(room_id: str):
    if room_id not in game_state.rooms:
        return
    
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Room).where(Room.id == room_id))
        room = result.scalar_one_or_none()
        if room:
            room.pieces = game_state.rooms[room_id]['pieces']
            room.hp = game_state.rooms[room_id]['hp']
            room.map_data = game_state.rooms[room_id]['map_data']
            room.music_url = game_state.rooms[room_id]['music_url']
            await db.commit()

@sio.event
async def connect(sid, environ, auth):
    print(f"Client connected: {sid}")

@sio.event
async def disconnect(sid):
    if sid in sid_to_room:
        room_id = sid_to_room[sid]
        # Сохраняем состояние при отключении
        await save_room_state(room_id)
        del sid_to_room[sid]
    print(f"Client disconnected: {sid}")

@sio.event
async def join_room(sid, data):
    room_id = data.get('room_id')
    if room_id:
        sid_to_room[sid] = room_id
        sio.enter_room(sid, room_id)
        
        # Пытаемся загрузить из БД
        if room_id not in game_state.rooms:
            loaded = await load_room_state(room_id)
            if not loaded:
                # Если нет в БД — создаём пустую
                game_state.get_room(room_id)
        
        room = game_state.get_room(room_id)
        await sio.emit('init_state', {
            'pieces': room['pieces'],
            'hp': room['hp'],
            'map': room['map_data'],
            'music': room['music_url']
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
    
    current = room['pieces'].get(piece_id, {'q': 0, 'r': 0})
    from_q, from_r = current['q'], current['r']
    
    if hex_distance(from_q, from_r, to_q, to_r) == 1:
        room['pieces'][piece_id] = {'q': to_q, 'r': to_r}
        await sio.emit('piece_moved', {
            'piece_id': piece_id,
            'from_q': from_q,
            'from_r': from_r,
            'to_q': to_q,
            'to_r': to_r
        }, room=room_id, skip_sid=sid)
        
        # Сохраняем в БД после каждого хода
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
        room['hp'][player_id] = hp_value
        await sio.emit('hp_updated', {
            'player_id': player_id,
            'hp_value': hp_value
        }, room=room_id)
        
        # Сохраняем в БД
        await save_room_state(room_id)
