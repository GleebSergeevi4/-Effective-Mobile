# -*- coding: utf-8 -*-
import asyncio
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Настройки приложения"""
    DB_USER : str
    DB_PASSWORD : str
    DB_NAME : str
    DB_HOST : str
    DB_PORT : int

    SECRET_KEY : str

    model_config = {
        "env_file" : ".env",
        "env_file_encoding" : "utf-8"
    }

    @property
    def get_database_url(self) -> str:
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    @property
    def get_jwt_secret_key(self) -> str:
        return f"{self.SECRET_KEY}"

settings = Settings()