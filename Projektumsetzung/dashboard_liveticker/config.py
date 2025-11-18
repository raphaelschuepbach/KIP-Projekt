from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    BACKEND_URL: str = "http://localhost:8000"
    WS_URL: str = "ws://localhost:8000"
    UPDATE_INTERVAL: int = 2  # Sekunden
    ML_MODEL_PATH: str = "./ml/model.pkl"
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # Ignoriere zusätzliche Felder in .env (z.B. OPENAI_API_KEY)


settings = Settings()

