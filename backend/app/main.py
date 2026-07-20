from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .sockets.game_socket import sio
from .routers import auth, maps
from .database import init_db
import socketio.asgi

# Инициализируем БД
init_db()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(maps.router, prefix="/api")

app_asgi = socketio.ASGIApp(sio, app)
