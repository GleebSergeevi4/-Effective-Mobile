# -*- coding: utf-8 -*-
from passlib.context import CryptContext


class PasswordHandler():
    def __init__(self):
        self.context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def get_hash_password(self, password : str) -> str:
        """Хеширование пароля"""
        # bcrypt ограничение - максимум 72 байта
        if len(password.encode('utf-8')) > 72:
            password = password[:72]
        return self.context.hash(password)
    
    def verify_password(self, hash : str, password : str) -> bool:
        """Проверка пароля"""
        # Обрезаем пароль также при проверке
        if len(password.encode('utf-8')) > 72:
            password = password[:72]
        return self.context.verify(password, hash)

        
password_handler = PasswordHandler()