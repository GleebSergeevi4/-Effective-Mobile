# -*- coding: utf-8 -*-
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Sequence, Any

from app.utils.roles import can_modify_role
from app.utils.makehash import password_handler
from app.utils.jwt import jwt_handler
from app.users.model import User, Roles
from app.utils.crud import Crud

from app.users.schema import (
    RegistrationRequest, AuthorizationRequest, 
    UpdateProfileRequest, ChangePasswordRequest
)

class UserResponse(Crud):
    model = User

    async def registration(
            self,
            session : AsyncSession,
            data : RegistrationRequest
    ) -> None:
        try:
            hashpassword = password_handler.get_hash_password(data.password)

            user_data = {
                "first_name": data.first_name,
                "last_name": data.last_name,
                "email": data.email,
                "password": hashpassword,
                "is_active": True,
            }

            await self.add(session=session, **user_data)
            await session.commit()
            
        except Exception as e:
            await session.rollback()
            raise ValueError(f"Ошибка: {e}")
    
    async def authorization(
            self,
            session : AsyncSession,
            data : AuthorizationRequest
    ) -> str:
        try:
            exist_user = await self.filter_by(session=session, email=data.email)
            if not exist_user:
                raise ValueError("Пользователь не найден")
            
            if not password_handler.verify_password(
                hash=exist_user.password, 
                password=data.password
            ):
                raise ValueError("Неверный пароль")
            
            return jwt_handler.create_access_token(exist_user.id, exist_user.role.value)
            
        except Exception as e:
            raise ValueError(f"Ошибка авторизации: {str(e)}")

    async def update_user_role(
            self,
            session: AsyncSession,
            user_id: int,
            new_role: Roles,
            current_user_role: str = "admin"
    ) -> bool:
        try:
            if not can_modify_role(current_user_role, new_role.value):
                raise ValueError(f"Недостаточно прав для названичения роли: {new_role.value}")
            
            user = await self.get_by_id(session=session, id=user_id)
            if not user:
                raise ValueError("Пользователь не найден")
            
            if user.role == Roles.superuser and current_user_role != "superuser":
                raise ValueError("Только суперюзер может менять эту роль")
            
            old_role = user.role.value
            user.role = new_role
            await session.commit()
            
            return True
            
        except Exception as e:
            await session.rollback()
            raise ValueError(f"Ошибка: {str(e)}")
    
    async def get_all_users(
            self,
            session: AsyncSession
    ) -> Sequence[Any]:
        try:
            return await self.get_all(session=session)
        except Exception as e:
            raise ValueError(f"Ошибка: {str(e)}")

    async def update_profile(
            self,
            session: AsyncSession,
            user_id: int,
            first_name: str | None = None,
            last_name: str | None = None,
            email: str | None = None
    ) -> User:

        try:
            user = await self.get_by_id(session=session, id=user_id)
            if not user:
                raise ValueError("Пользователь не найден")
            
            if not user.is_active:
                raise ValueError("Аккаунт пользователя деактивирован")

            # Проверяем уникальность email, если он обновляется
            if email and email != user.email:
                existing_user = await self.filter_by(session=session, email=email)
                if existing_user:
                    raise ValueError("Email уже используется")
                user.email = email

            if first_name:
                user.first_name = first_name
            if last_name:
                user.last_name = last_name

            await session.commit()
            await session.refresh(user)
            return user
            
        except Exception as e:
            await session.rollback()
            raise ValueError(f"Ошибка обновления профиля: {str(e)}")

    async def change_password(
            self,
            session: AsyncSession,
            user_id: int,
            current_password: str,
            new_password: str
    ) -> bool:
        """
        Изменяет пароль пользователя
        """
        try:
            user = await self.get_by_id(session=session, id=user_id)
            if not user:
                raise ValueError("Пользователь не найден")
            
            if not user.is_active:
                raise ValueError("Аккаунт пользователя деактивирован")

            # Проверяем текущий пароль
            if not password_handler.verify_password(user.password, current_password):
                raise ValueError("Текущий пароль неверный")

            # Устанавливаем новый пароль
            user.password = password_handler.get_hash_password(new_password)
            await session.commit()
            
            return True
            
        except Exception as e:
            await session.rollback()
            raise ValueError(f"Ошибка изменения пароля: {str(e)}")

    async def soft_delete_user(
            self,
            session: AsyncSession,
            user_id: int
    ) -> str:
        """
        Мягкое удаление пользователя (деактивация)
        """
        try:
            user = await self.get_by_id(session=session, id=user_id)
            if not user:
                raise ValueError("Пользователь не найден")
            
            if not user.is_active:
                raise ValueError("Пользователь уже деактивирован")

            # Мягкое удаление - устанавливаем is_active = False
            user.is_active = False
            await session.commit()
            
            return user.email
            
        except Exception as e:
            await session.rollback()
            raise ValueError(f"Ошибка удаления пользователя: {str(e)}")

user_response = UserResponse()