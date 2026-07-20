from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import jwt
import uuid
from ..config import settings

router = APIRouter()

class AuthData(BaseModel):
    code: str

class AuthResponse(BaseModel):
    token: str
    role: str
    room_id: str

@router.post("/auth", response_model=AuthResponse)
async def auth(data: AuthData):
    code = data.code.strip()
    
    # Если код 333 — АДМИН (не комната!)
    if code == "333":
        role = "admin"
        # Создаём админскую комнату для управления
        room_id = f"admin_{uuid.uuid4().hex[:8]}"
    else:
        # Иначе игрок в комнате game_код
        role = "player"
        room_id = f"game_{code}"
    
    token = jwt.encode(
        {"role": role, "room_id": room_id},
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    
    print(f"🔐 Auth: code={code}, role={role}, room_id={room_id}")
    
    return AuthResponse(token=token, role=role, room_id=room_id)
