# -*- coding: utf-8 -*-
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.rbac.model import (
    Role, Resource, Action, Permission, UserRole, AuditLog,
    role_permissions, user_resources, ActionType, ResourceType
)
from app.users.model import User
from app.utils.crud import Crud


class RBACService(Crud):

    async def check_user_permission(
        self,
        session: AsyncSession,
        user_id: int,
        resource_name: str,
        action_name: str
    ) -> bool:
        """
        Проверяет, есть ли у пользователя право на выполнение действия с ресурсом
        
        Args:
            session: Сессия БД
            user_id: ID пользователя
            resource_name: Название ресурса
            action_name: Название действия
            
        Returns:
            bool: True если есть право, False - если нет
        """
        try:
            # Получаем активные роли пользователя
            user_roles_query = select(UserRole.role_id).where(
                and_(
                    UserRole.user_id == user_id,
                    UserRole.is_active == True,
                    UserRole.revoked_at.is_(None)
                )
            )
            user_role_ids = await session.execute(user_roles_query)
            role_ids = [row[0] for row in user_role_ids]

            if not role_ids:
                return False

            # Находим нужный ресурс и действие
            resource_query = select(Resource.id).where(
                and_(Resource.name == resource_name, Resource.is_active == True)
            )
            resource_result = await session.execute(resource_query)
            resource_id = resource_result.scalar_one_or_none()

            action_query = select(Action.id).where(
                and_(Action.name == action_name, Action.is_active == True)
            )
            action_result = await session.execute(action_query)
            action_id = action_result.scalar_one_or_none()

            if not resource_id or not action_id:
                return False

            # Проверяем есть ли разрешение у роли
            permission_query = select(Permission.id).where(
                and_(
                    Permission.resource_id == resource_id,
                    Permission.action_id == action_id
                )
            ).join(role_permissions).where(
                role_permissions.c.role_id.in_(role_ids)
            )

            permission_result = await session.execute(permission_query)
            return permission_result.scalar_one_or_none() is not None

        except Exception as e:
            return False

    async def assign_role_to_user(
        self,
        session: AsyncSession,
        user_id: int,
        role_name: str,
        granted_by: int
    ) -> bool:
        """
        Назначает роль пользователю
        """
        try:
            # Находим роль
            role_query = select(Role).where(Role.name == role_name)
            role_result = await session.execute(role_query)
            role = role_result.scalar_one_or_none()

            if not role:
                raise ValueError(f"Роль '{role_name}' не найдена")

            # Проверяем, нет ли уже активной роли
            existing_query = select(UserRole).where(
                and_(
                    UserRole.user_id == user_id,
                    UserRole.role_id == role.id,
                    UserRole.is_active == True,
                    UserRole.revoked_at.is_(None)
                )
            )
            existing_result = await session.execute(existing_query)
            existing_role = existing_result.scalar_one_or_none()

            if existing_role:
                return True  # Роль уже назначена

            # Создаем новую связь
            user_role = UserRole(
                user_id=user_id,
                role_id=role.id,
                granted_by=granted_by,
                is_active=True
            )
            session.add(user_role)
            await session.commit()

            return True

        except Exception as e:
            await session.rollback()
            raise ValueError(f"Ошибка назначения роли: {str(e)}")

    async def revoke_role_from_user(
        self,
        session: AsyncSession,
        user_id: int,
        role_name: str
    ) -> bool:
        """
        Отзывает роль у пользователя
        """
        try:
            # Находим роль
            role_query = select(Role).where(Role.name == role_name)
            role_result = await session.execute(role_query)
            role = role_result.scalar_one_or_none()

            if not role:
                raise ValueError(f"Роль '{role_name}' не найдена")

            # Найти активную связь
            user_role_query = select(UserRole).where(
                and_(
                    UserRole.user_id == user_id,
                    UserRole.role_id == role.id,
                    UserRole.is_active == True,
                    UserRole.revoked_at.is_(None)
                )
            )
            user_role_result = await session.execute(user_role_query)
            user_role = user_role_result.scalar_one_or_none()

            if not user_role:
                return True  # Роли нет у пользователя

            # Отзываем роль
            user_role.is_active = False
            user_role.revoked_at = datetime.utcnow()
            
            await session.commit()
            return True

        except Exception as e:
            await session.rollback()
            raise ValueError(f"Ошибка отзыва роли: {str(e)}")

    async def get_user_permissions(
        self,
        session: AsyncSession, 
        user_id: int
    ) -> List[Dict[str, str]]:
        """
        Получает все разрешения пользователя
        """
        try:
            query = select(
                Resource.name.label("resource"),
                Action.name.label("action"),
                Role.name.label("role")
            ).select_from(
                UserRole
            ).join(Role).join(role_permissions).join(Permission).join(Resource).join(Action).where(
                and_(
                    UserRole.user_id == user_id,
                    UserRole.is_active == True,
                    UserRole.revoked_at.is_(None),
                    Resource.is_active == True,
                    Action.is_active == True
                )
            )

            result = await session.execute(query)
            permissions = []
            for row in result:
                permissions.append({
                    "resource": row.resource,
                    "action": row.action,
                    "role": row.role
                })

            return permissions

        except Exception as e:
            raise ValueError(f"Ошибка получения разрешений: {str(e)}")

    async def log_user_action(
        self,
        session: AsyncSession,
        user_id: int,
        action: str,
        resource: str,
        resource_id: str = None,
        details: str = None,
        ip_address: str = None,
        user_agent: str = None,
        success: bool = True,
        error_message: str = None
    ) -> None:
        """
        Записывает действие пользователя в журнал аудита
        """
        try:
            audit_log = AuditLog(
                user_id=user_id,
                action=action,
                resource=resource,
                resource_id=resource_id,
                details=details,
                ip_address=ip_address,
                user_agent=user_agent,
                success=success,
                error_message=error_message
            )
            session.add(audit_log)
            await session.commit()

        except Exception as e:
            await session.rollback()
            # Не поднимаем исключение, чтобы не нарушать основной процесс
            pass

    async def get_audit_logs(
        self,
        session: AsyncSession,
        user_id: int = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Получает записи журнала аудита
        """
        try:
            query = select(AuditLog).order_by(AuditLog.timestamp.desc()).limit(limit)
            
            if user_id:
                query = query.where(AuditLog.user_id == user_id)

            result = await session.execute(query)
            logs = []
            
            for row in result.scalars():
                logs.append({
                    "id": row.id,
                    "user_id": row.user_id,
                    "action": row.action,
                    "resource": row.resource,
                    "resource_id": row.resource_id,
                    "details": row.details,
                    "ip_address": row.ip_address,
                    "user_agent": row.user_agent,
                    "success": row.success,
                    "error_message": row.error_message,
                    "timestamp": row.timestamp
                })

            return logs

        except Exception as e:
            raise ValueError(f"Ошибка получения логов: {str(e)}")


# Экземпляр сервиса
rbac_service = RBACService()