# -*- coding: utf-8 -*-
"""
Роутер для системы управления правами доступа (RBAC)
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any

from app.settings.database import get_db_session
from app.rbac.dependencies import get_rbac_service, require_admin_panel_manage
from app.rbac.core import RBACService
from app.users.dependencies import get_current_user

router = APIRouter(prefix="/rbac", tags=["RBAC"])


@router.get(
    "/my-permissions",
    response_model=List[Dict[str, str]]
)
async def get_my_permissions(
    current_user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
    rbac_service: RBACService = Depends(get_rbac_service)
):
    """
    Получить все разрешения текущего пользователя
    """
    try:
        permissions = await rbac_service.get_user_permissions(
            session=session,
            user_id=current_user["id"]
        )
        return permissions
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка получения разрешений"
        )


@router.get(
    "/user/{user_id}/permissions",
    response_model=List[Dict[str, str]],
    dependencies=[Depends(require_admin_panel_manage)]
)
async def get_user_permissions(
    user_id: int,
    session: AsyncSession = Depends(get_db_session),
    rbac_service: RBACService = Depends(get_rbac_service)
):
    """
    Получить все разрешения указанного пользователя (только для администраторов)
    """
    try:
        permissions = await rbac_service.get_user_permissions(
            session=session,
            user_id=user_id
        )
        return permissions
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка получения разрешений пользователя"
        )


@router.post(
    "/user/{user_id}/role/{role_name}",
    dependencies=[Depends(require_admin_panel_manage)]
)
async def assign_role_to_user(
    user_id: int,
    role_name: str,
    current_user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
    rbac_service: RBACService = Depends(get_rbac_service)
):
    """
    Назначить роль пользователю (только для администраторов)
    """
    try:
        success = await rbac_service.assign_role_to_user(
            session=session,
            user_id=user_id,
            role_name=role_name,
            granted_by=current_user["id"]
        )
        
        if success:
            return {"message": f"Роль '{role_name}' успешно назначена пользователю"}
        else:
            raise ValueError("Ошибка назначения роли")
            
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка назначения роли"
        )


@router.delete(
    "/user/{user_id}/role/{role_name}",
    dependencies=[Depends(require_admin_panel_manage)]
)
async def revoke_role_from_user(
    user_id: int,
    role_name: str,
    session: AsyncSession = Depends(get_db_session),
    rbac_service: RBACService = Depends(get_rbac_service)
):
    """
    Отозвать роль у пользователя (только для администраторов)
    """
    try:
        success = await rbac_service.revoke_role_from_user(
            session=session,
            user_id=user_id,
            role_name=role_name
        )
        
        if success:
            return {"message": f"Роль '{role_name}' успешно отозвана у пользователя"}
        else:
            raise ValueError("Ошибка отзыва роли")
            
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка отзыва роли"
        )


@router.get(
    "/audit-logs",
    response_model=List[Dict[str, Any]],
    dependencies=[Depends(require_admin_panel_manage)]
)
async def get_audit_logs(
    user_id: int = None,
    limit: int = 100,
    session: AsyncSession = Depends(get_db_session),
    rbac_service: RBACService = Depends(get_rbac_service)
):
    """
    Получить журнал аудита (только для администраторов)
    """
    try:
        logs = await rbac_service.get_audit_logs(
            session=session,
            user_id=user_id,
            limit=limit
        )
        return logs
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка получения журнала аудита"
        )


@router.get(
    "/my-audit-logs",
    response_model=List[Dict[str, Any]]
)
async def get_my_audit_logs(
    limit: int = 50,
    current_user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
    rbac_service: RBACService = Depends(get_rbac_service)
):
    """
    Получить свой журнал действий
    """
    try:
        logs = await rbac_service.get_audit_logs(
            session=session,
            user_id=current_user["id"],
            limit=limit
        )
        return logs
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка получения журнала действий"
        )