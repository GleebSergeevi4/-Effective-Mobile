# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.settings.database import get_db_session
from app.users.core import UserResponse
from app.users.dependencies import (
    get_user_service, get_current_user, 
    require_admin, require_superuser, require_user
)
from app.users.model import Roles
from app.users.schema import (
    RegistrationResponse, RegistrationRequest,
    AuthorizationRequest, AuthorizationResponse,
    UserProfileResponse, UpdateRoleRequest,
    UpdateProfileRequest, UpdateProfileResponse,
    ChangePasswordRequest, LogoutResponse, DeleteUserResponse
)

router = APIRouter(prefix="/user", tags=["users"])


@router.post(
    "/register", 
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_user(
    data: RegistrationRequest,
    session: AsyncSession = Depends(get_db_session),
    user_service: UserResponse = Depends(get_user_service)
) -> RegistrationResponse:
    """
    Регистрация пользователя
    """
    try:
        await user_service.registration(session=session, data=data)
        return RegistrationResponse(
            message="Регистрация успешна",
            email=data.email
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Регистрация провалена"
        )


@router.post(
    "/login",
    response_model=AuthorizationResponse,
)
async def login_user(
    data: AuthorizationRequest,
    session: AsyncSession = Depends(get_db_session),
    user_service: UserResponse = Depends(get_user_service)
) -> AuthorizationResponse:
    """
    Эндпоинт авторизации
    """
    try:
        token = await user_service.authorization(session=session, data=data)
        
        if isinstance(token, str) and ("not exist" in token or "invalid" in token):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=token
            )
            
        return AuthorizationResponse(
            access_token=token,
            token_type="bearer"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Авторизация провалена"
        )


@router.get(
    "/me", 
    response_model=UserProfileResponse
)
async def get_user_profile(
    current_user: dict = Depends(get_current_user)
):
    """Получить профиль текущего пользователя"""
    return current_user


@router.get(
    "/all",
    response_model=List[UserProfileResponse],
    dependencies=[Depends(require_admin())]
)
async def get_all_users(
    session: AsyncSession = Depends(get_db_session),
    user_service: UserResponse = Depends(get_user_service)
):
    """
    Получить всех пользователей, админ
    """
    try:
        users = await user_service.get_all_users(session=session)
        return [
            {
                "id": user.id,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "role": user.role.value,
                "is_active": user.is_active,
                "created_at": user.created_at
            }
            for user in users
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка"
        )


@router.put(
    "/role",
    dependencies=[Depends(require_admin())]
)
async def update_user_role(
    data: UpdateRoleRequest,
    current_user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
    user_service: UserResponse = Depends(get_user_service)
):
    """
    Обновить роль пользователя
    """
    try:
        await user_service.update_user_role(
            session=session,
            user_id=data.user_id,
            new_role=data.new_role,
            current_user_role=current_user["role"]
        )
        return {"message": "Роль обновлена успешно"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка"
        )


@router.get(
    "/user-only",
    dependencies=[Depends(require_user())]
)
async def user_only_endpoint():
    """
    Доступен всем авторизованным пользователям
    """
    return {"message": "Вы авторизованы"}


@router.get(
    "/admin-only", 
    dependencies=[Depends(require_admin())]
)
async def admin_only_endpoint():
    """
    Доступен только админам и суперюзерам
    """
    return {"message": "Вы админ или суперюзер"}


@router.get(
    "/superuser-only",
    dependencies=[Depends(require_superuser())]
)
async def superuser_only_endpoint():
    """
    Доступен только суперюзерам
    """
    return {"message": "Вы супер юзер"}


@router.post(
    "/logout",
    response_model=LogoutResponse
)
async def logout_user(
    current_user: dict = Depends(get_current_user)
):
    """
    Выход из системы
    Примечание: В JWT-based системе фактический logout происходит на клиенте
    путем удаления токена. Этот эндпоинт для логирования действия.
    """
    return LogoutResponse(
        message="Выход выполнен успешно"
    )


@router.patch(
    "/me/profile",
    response_model=UpdateProfileResponse
)
async def update_my_profile(
    data: UpdateProfileRequest,
    current_user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
    user_service: UserResponse = Depends(get_user_service)
):
    """
    Обновление профиля текущего пользователя
    """
    try:
        updated_user = await user_service.update_profile(
            session=session,
            user_id=current_user["id"],
            first_name=data.first_name,
            last_name=data.last_name,
            email=data.email
        )
        
        return UpdateProfileResponse(
            message="Профиль обновлен успешно",
            user=UserProfileResponse(
                id=updated_user.id,
                email=updated_user.email,
                first_name=updated_user.first_name,
                last_name=updated_user.last_name,
                role=updated_user.role.value,
                is_active=updated_user.is_active,
                created_at=updated_user.created_at
            )
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка обновления профиля"
        )


@router.patch(
    "/me/password"
)
async def change_my_password(
    data: ChangePasswordRequest,
    current_user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
    user_service: UserResponse = Depends(get_user_service)
):
    """
    Изменение пароля текущего пользователя
    """
    try:
        await user_service.change_password(
            session=session,
            user_id=current_user["id"],
            current_password=data.current_password,
            new_password=data.new_password
        )
        
        return {"message": "Пароль изменен успешно"}
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка изменения пароля"
        )


@router.delete(
    "/me",
    response_model=DeleteUserResponse
)
async def delete_my_account(
    current_user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
    user_service: UserResponse = Depends(get_user_service)
):
    """
    Мягкое удаление собственного аккаунта
    """
    try:
        deleted_email = await user_service.soft_delete_user(
            session=session,
            user_id=current_user["id"]
        )
        
        return DeleteUserResponse(
            message="Аккаунт деактивирован успешно",
            deleted_user_email=deleted_email
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка удаления аккаунта"
        )


@router.delete(
    "/{user_id}",
    dependencies=[Depends(require_admin())],
    response_model=DeleteUserResponse
)
async def delete_user_by_admin(
    user_id: int,
    current_user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
    user_service: UserResponse = Depends(get_user_service)
):
    """
    Мягкое удаление пользователя администратором
    """
    try:
        # Проверяем, что пользователь не пытается удалить сам себя
        if user_id == current_user["id"]:
            raise ValueError("Нельзя удалить собственный аккаунт через этот эндпоинт")
            
        deleted_email = await user_service.soft_delete_user(
            session=session,
            user_id=user_id
        )
        
        return DeleteUserResponse(
            message="Пользователь деактивирован администратором",
            deleted_user_email=deleted_email
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка удаления пользователя"
        )