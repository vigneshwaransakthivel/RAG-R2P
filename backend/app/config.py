from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str = "sqlite:///./rag_r2p_prototype.db"
    storage_path: str = "./storage"

    class Config:
        env_file = ".env"

settings = Settings()
