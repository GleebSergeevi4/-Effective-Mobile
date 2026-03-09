# -*- coding: utf-8 -*-
import enum
from datetime import datetime
from typing import List, TYPE_CHECKING
from app.settings.database import BaseModel

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Boolean, Text, DateTime, ForeignKey, func, Table, Column

if TYPE_CHECKING:
    from app.users.model import User

# Таблица связей многие-ко-многим для ролей и разрешений
role_permissions = Table(
    'role_permissions',
    BaseModel.metadata,
    Column('role_id', Integer, ForeignKey('roles.id'), primary_key=True),
    Column('permission_id', Integer, ForeignKey('permissions.id'), primary_key=True)
)

# Таблица связей многие-ко-многим для пользователей и ресурсов (индивидуальные права)
user_resources = Table(
    'user_resources', 
    BaseModel.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('resource_id', Integer, ForeignKey('resources.id'), primary_key=True),
    Column('action_id', Integer, ForeignKey('actions.id'), primary_key=True)
)


class ActionType(enum.Enum):
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    EXECUTE = "execute"
    MANAGE = "manage"


class ResourceType(enum.Enum):
    USER = "user"
    ADMIN_PANEL = "admin_panel"
    REPORTS = "reports"
    SETTINGS = "settings"
    API_DOCS = "api_docs"
    DATABASE = "database"


class Role(BaseModel):
    """Роли в системе"""
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Связь многие-ко-многим с разрешениями
    permissions: Mapped[List["Permission"]] = relationship(
        "Permission", secondary=role_permissions, back_populates="roles"
    )


class Resource(BaseModel):
    """Ресурсы системы"""
    __tablename__ = "resources"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    resource_type: Mapped[ResourceType] = mapped_column(nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Связь с разрешениями
    permissions: Mapped[List["Permission"]] = relationship("Permission", back_populates="resource")


class Action(BaseModel):
    """Действия, которые можно выполнять с ресурсами"""  
    __tablename__ = "actions"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    action_type: Mapped[ActionType] = mapped_column(nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Связь с разрешениями
    permissions: Mapped[List["Permission"]] = relationship("Permission", back_populates="action")


class Permission(BaseModel):
    """Разрешения - связка ресурса и действия"""
    __tablename__ = "permissions"

    id: Mapped[int] = mapped_column(primary_key=True)
    resource_id: Mapped[int] = mapped_column(ForeignKey("resources.id"), nullable=False)
    action_id: Mapped[int] = mapped_column(ForeignKey("actions.id"), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Обратные связи
    resource: Mapped["Resource"] = relationship("Resource", back_populates="permissions")
    action: Mapped["Action"] = relationship("Action", back_populates="permissions")
    roles: Mapped[List["Role"]] = relationship(
        "Role", secondary=role_permissions, back_populates="permissions"
    )


class UserRole(BaseModel):
    """Связь пользователей с ролями"""
    __tablename__ = "user_roles" 

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)
    granted_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=True)  # Кто назначил роль
    granted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    revoked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Связи
    user: Mapped["User"] = relationship("User", foreign_keys=[user_id])
    role: Mapped["Role"] = relationship("Role")
    granted_by_user: Mapped["User"] = relationship("User", foreign_keys=[granted_by])


class AuditLog(BaseModel):
    """Журнал аудита действий пользователей"""
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    resource: Mapped[str] = mapped_column(String(100), nullable=False)
    resource_id: Mapped[str] = mapped_column(String(50), nullable=True)
    details: Mapped[str] = mapped_column(Text, nullable=True)
    ip_address: Mapped[str] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[str] = mapped_column(Text, nullable=True)
    success: Mapped[bool] = mapped_column(Boolean, default=True)
    error_message: Mapped[str] = mapped_column(Text, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Связь с пользователем
    user: Mapped["User"] = relationship("User")