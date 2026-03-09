# -*- coding: utf-8 -*-
from functools import lru_cache
from typing import List
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.settings.database import get_db_session
from app.users.core import UserResponse, user_response
from app.users.model import Roles
from app.utils.jwt import jwt_handler

security = HTTPBearer()

def get_user_service() -> UserResponse:
    return user_response

async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> int:
    """
    Извлекает id из JWT токена.
    """
    token = credentials.credentials
    
    try:
        decode = jwt_handler.decode_token(token)
        user_id: int = decode.get("id")
        
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        return user_id
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}"
        )

async def get_current_user_role(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    """
    Извлекает роль из JWT токена.
    """
    token = credentials.credentials
    
    try:
        decode = jwt_handler.decode_token(token)
        role: str = decode.get("role", "user")
        
        return role
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}"
        )

def require_roles(allowed_roles: List[Roles]):
    """
    Зависимость для проверки ролей пользователя.
    
    Args:
        allowed_roles: Список разрешенных ролей
        
    Returns:
        Функция зависимости
    """
    async def check_role(
        role: str = Depends(get_current_user_role)
    ) -> str:
        if role not in [r.value for r in allowed_roles]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {[r.value for r in allowed_roles]}"
            )
        return role
    
    return check_role

async def get_current_user(
    user_id: int = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db_session),
    user_service: UserResponse = Depends(get_user_service)
) -> dict:
    """
    Текущий пользователь.
    """
    user = await user_service.get_by_id(session=session, id=user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    return {
        "id": user.id,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "role": user.role.value,
        "is_active": user.is_active,
        "created_at": user.created_at
    }

def require_admin():
    return require_roles([Roles.admin, Roles.superuser])

def require_superuser():
    return require_roles([Roles.superuser])

def require_user():
    return require_roles([Roles.user, Roles.admin, Roles.superuser])
