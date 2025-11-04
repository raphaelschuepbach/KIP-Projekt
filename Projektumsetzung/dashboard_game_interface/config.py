from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    BACKEND_URL: str = "http://localhost:8000"
    WS_URL: str = "ws://localhost:8000"
    LOCAL_DB_PATH: str = "./local_game_interface.db"
    SYNC_INTERVAL: int = 5  # Sekunden
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

