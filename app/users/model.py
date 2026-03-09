# -*- coding: utf-8 -*-
import enum
from datetime import datetime
from typing import List, TYPE_CHECKING
from app.settings.database import BaseModel

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Boolean, Enum, DateTime, func

if TYPE_CHECKING:
    from app.rbac.model import UserRole, AuditLog

class Roles(enum.Enum):
    user = "user"
    admin = "admin"
    superuser = "superuser"

class User(BaseModel):
    """Модель пользователей"""
    __tablename__ = "users"

    id : Mapped[int] = mapped_column(primary_key=True)
    first_name : Mapped[str] = mapped_column(String(30), nullable=False)
    last_name : Mapped[str] = mapped_column(String(30), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password : Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    is_active : Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    role : Mapped[Roles] = mapped_column(Enum(Roles), nullable=False, default=Roles.user)
    
    # Связи с RBAC системой (отложенная загрузка для избежания циклических импортов)
    user_roles: Mapped[List["UserRole"]] = relationship("UserRole", back_populates="user", foreign_keys="UserRole.user_id", lazy="select")
    granted_roles: Mapped[List["UserRole"]] = relationship("UserRole", back_populates="granted_by_user", foreign_keys="UserRole.granted_by", lazy="select")
    audit_logs: Mapped[List["AuditLog"]] = relationship("AuditLog", back_populates="user", lazy="select")