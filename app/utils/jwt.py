# -*- coding: utf-8 -*-
import jwt
from datetime import datetime, timedelta, timezone
from app.settings.config import settings


class JWTHandler:
    
    def __init__(self):
        self.secret_key = settings.SECRET_KEY
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 60

    def create_access_token(self, id: int, role: str = "user") -> str:
        # Создаем access токен с ролью пользователя
        expire = datetime.now(timezone.utc) + timedelta(self.access_token_expire_minutes)
        encode = {
            "type": "access",
            "id": id,
            "role": role,
            "exp": expire,
        }
        return jwt.encode(encode, self.secret_key, algorithm=self.algorithm)
    
    def decode_token(self, token: str) -> dict:
        """
        Декодирует JWT токен
        
        Args:
            token: JWT токен для декодирования
        Returns:
            dict: Данные из токена
        Raises:
            jwt.ExpiredSignatureError: Если токен истек
            jwt.InvalidTokenError: Если токен невалидный
        """
        try:
            result = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return result
        except jwt.ExpiredSignatureError:
            raise ValueError("Время токена истекло")
        except jwt.InvalidTokenError:
            raise ValueError("Неверный токен")
        
jwt_handler = JWTHandler()