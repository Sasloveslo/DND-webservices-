from fastapi import APIRouter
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
    if data.code == "333":
        room_id = f"admin_{uuid.uuid4().hex[:8]}"
        token = jwt.encode(
            {"role": "admin", "room_id": room_id},
            settings.SECRET_KEY,
            algorithm=settings.ALGORITHM
        )
        return AuthResponse(token=token, role="admin", room_id=room_id)
    else:
        room_id = f"game_{data.code}"
        token = jwt.encode(
            {"role": "player", "room_id": room_id},
            settings.SECRET_KEY,
            algorithm=settings.ALGORITHM
        )
        return AuthResponse(token=token, role="player", room_id=room_id)
