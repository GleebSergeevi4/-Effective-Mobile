# -*- coding: utf-8 -*-
from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Callable, Optional

from app.settings.database import get_db_session
from app.rbac.core import rbac_service
from app.users.dependencies import get_current_user


def require_permission(resource: str, action: str) -> Callable:
    # Проверяет права доступа к ресурсу
    async def permission_checker(
        request: Request,
        current_user: dict = Depends(get_current_user),
        session: AsyncSession = Depends(get_db_session)
    ) -> dict:
        try:
            # Проверяем права доступа
            has_permission = await rbac_service.check_user_permission(
                session=session,
                user_id=current_user["id"],
                resource_name=resource,
                action_name=action
            )

            if not has_permission:
                # Логируем неудачную попытку доступа
                await rbac_service.log_user_action(
                    session=session,
                    user_id=current_user["id"],
                    action=f"access_denied_{action}",
                    resource=resource,
                    ip_address=request.client.host if request.client else None,
                    user_agent=request.headers.get("user-agent"),
                    success=False,
                    error_message=f"Доступ запрещен к ресурсу '{resource}' с действием '{action}'"
                )
                
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Недостаточно прав для доступа к ресурсу '{resource}'"
                )

            # Логируем успешный доступ
            await rbac_service.log_user_action(
                session=session,
                user_id=current_user["id"],
                action=f"access_granted_{action}",
                resource=resource,
                ip_address=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
                success=True
            )

            return current_user

        except HTTPException:
            raise
        except Exception as e:
            # Логируем ошибку
            await rbac_service.log_user_action(
                session=session,
                user_id=current_user.get("id", 0),
                action=f"access_error_{action}",
                resource=resource,
                ip_address=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
                success=False,
                error_message=str(e)
            )
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Ошибка проверки прав доступа"
            )

    return permission_checker


def get_rbac_service():
    return rbac_service


# Предопределенные проверки для быстрого использования
require_user_read = require_permission("user", "read")
require_user_create = require_permission("user", "create") 
require_user_update = require_permission("user", "update")
require_user_delete = require_permission("user", "delete")

require_admin_panel_access = require_permission("admin_panel", "read")
require_admin_panel_manage = require_permission("admin_panel", "manage")

require_reports_read = require_permission("reports", "read")
require_reports_create = require_permission("reports", "create")

require_settings_read = require_permission("settings", "read")
require_settings_update = require_permission("settings", "update")

require_api_docs_read = require_permission("api_docs", "read")

require_database_read = require_permission("database", "read")
require_database_manage = require_permission("database", "manage")