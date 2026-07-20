from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SECRET_KEY: str = "dnd-super-secret-key"
    ALGORITHM: str = "HS256"

settings = Settings()
