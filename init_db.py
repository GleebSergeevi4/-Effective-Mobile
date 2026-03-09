# -*- coding: utf-8 -*-
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.settings.database import BaseModel, DATABASE_URL
from app.rbac.model import (
    Role, Resource, Action, Permission, UserRole,
    ActionType, ResourceType, role_permissions
)
from app.users.model import User, Roles
from app.utils.makehash import password_handler


async def init_test_data():
            
            # Роли
            roles_data = [
                {
                    "name": "user",
                    "description": "Обычный пользователь с базовыми правами",
                    "is_default": True
                },
                {
                    "name": "admin", 
                    "description": "Администратор с расширенными правами",
                    "is_default": False
                },
                {
                    "name": "superuser",
                    "description": "Суперпользователь с полными правами",
                    "is_default": False
                },
                {
                    "name": "moderator",
                    "description": "Модератор с правами на управление контентом",
                    "is_default": False
                }
            ]
            
            roles = {}
            for role_data in roles_data:
                role = Role(**role_data)
                session.add(role)
                await session.flush()
                roles[role_data["name"]] = role
            
            print("Роли созданы")
            print("Создание ресурсов...")
            
            # Ресурсы
            resources_data = [
                {
                    "name": "user",
                    "resource_type": ResourceType.USER,
                    "description": "Управление пользователями",
                    "is_active": True
                },
                {
                    "name": "admin_panel",
                    "resource_type": ResourceType.ADMIN_PANEL,
                    "description": "Административная панель",
                    "is_active": True
                },
                {
                    "name": "reports",
                    "resource_type": ResourceType.REPORTS,
                    "description": "Отчеты и аналитика",
                    "is_active": True
                },
                {
                    "name": "settings",
                    "resource_type": ResourceType.SETTINGS,
                    "description": "Настройки системы",
                    "is_active": True
                },
                {
                    "name": "api_docs",
                    "resource_type": ResourceType.API_DOCS,
                    "description": "Документация API",
                    "is_active": True
                },
                {
                    "name": "database",
                    "resource_type": ResourceType.DATABASE,
                    "description": "База данных",
                    "is_active": True
                }
            ]
            
            resources = {}
            for resource_data in resources_data:
                resource = Resource(**resource_data)
                session.add(resource)
                await session.flush()
                resources[resource_data["name"]] = resource
            
            print("Ресурсы созданы")
            print("Создание действий...")
            
            # Действия
            actions_data = [
                {
                    "name": "create",
                    "action_type": ActionType.CREATE,
                    "description": "Создание новых записей",
                    "is_active": True
                },
                {
                    "name": "read",
                    "action_type": ActionType.READ, 
                    "description": "Чтение данных",
                    "is_active": True
                },
                {
                    "name": "update",
                    "action_type": ActionType.UPDATE,
                    "description": "Обновление существующих записей",
                    "is_active": True
                },
                {
                    "name": "delete",
                    "action_type": ActionType.DELETE,
                    "description": "Удаление записей",
                    "is_active": True
                },
                {
                    "name": "manage",
                    "action_type": ActionType.MANAGE,
                    "description": "Полное управление ресурсом",
                    "is_active": True
                }
            ]
            
            actions = {}
            for action_data in actions_data:
                action = Action(**action_data)
                session.add(action)
                await session.flush()
                actions[action_data["name"]] = action
            
            print("Действия созданы")
            print("Создание разрешений...")
            
            # Разрешения для различных ролей
            permissions_map = {
                "user": [
                    # Обычные пользователи могут только читать свой профиль и API документацию
                    ("user", "read"),
                    ("api_docs", "read"),
                ],
                "moderator": [
                    # Модераторы + читать отчеты
                    ("user", "read"),
                    ("user", "update"),
                    ("api_docs", "read"),
                    ("reports", "read"),
                ],
                "admin": [
                    # Администраторы могут управлять пользователями и видеть админ панель
                    ("user", "read"),
                    ("user", "create"),
                    ("user", "update"),
                    ("user", "delete"),
                    ("admin_panel", "read"),
                    ("admin_panel", "manage"),
                    ("reports", "read"),
                    ("reports", "create"),
                    ("settings", "read"),
                    ("api_docs", "read"),
                ],
                "superuser": [
                    # Суперпользователи имеют полные права
                    ("user", "read"),
                    ("user", "create"),
                    ("user", "update"),
                    ("user", "delete"),
                    ("user", "manage"),
                    ("admin_panel", "read"),
                    ("admin_panel", "manage"),
                    ("reports", "read"),
                    ("reports", "create"),
                    ("reports", "update"),
                    ("reports", "delete"),
                    ("settings", "read"),
                    ("settings", "update"),
                    ("api_docs", "read"),
                    ("database", "read"),
                    ("database", "manage"),
                ]
            }
            
            # Создаем разрешения
            permissions = {}
            for role_name, role_permissions_list in permissions_map.items():
                role = roles[role_name]
                role_perms = []
                
                for resource_name, action_name in role_permissions_list:
                    resource = resources[resource_name]
                    action = actions[action_name]
                    
                    # Проверяем, существует ли уже такое разрешение
                    perm_key = f"{resource_name}_{action_name}"
                    if perm_key not in permissions:
                        permission = Permission(
                            resource_id=resource.id,
                            action_id=action.id,
                            description=f"Разрешение на {action.description.lower()} для ресурса {resource.description.lower()}"
                        )
                        session.add(permission)
                        await session.flush()
                        permissions[perm_key] = permission
                    
                    role_perms.append(permissions[perm_key])
                
                # Связываем роль с разрешениями
                role.permissions.extend(role_perms)
            
            print("Разрешения созданы")
            print("Создание тестовых пользователей...")
            
            # Тестовые пользователи
            test_users_data = [
                {
                    "first_name": "Иван",
                    "last_name": "Иванов",
                    "email": "user@example.com",
                    "password": password_handler.get_hash_password("password123"),
                    "is_active": True,
                    "role": Roles.user
                },
                {
                    "first_name": "Петр",
                    "last_name": "Петров", 
                    "email": "moderator@example.com",
                    "password": password_handler.get_hash_password("password123"),
                    "is_active": True,
                    "role": Roles.admin
                },
                {
                    "first_name": "Анна",
                    "last_name": "Сидорова",
                    "email": "admin@example.com",
                    "password": password_handler.get_hash_password("password123"),
                    "is_active": True,
                    "role": Roles.admin
                },
                {
                    "first_name": "Супер",
                    "last_name": "Пользователь",
                    "email": "superuser@example.com",
                    "password": password_handler.get_hash_password("password123"),
                    "is_active": True,
                    "role": Roles.superuser
                }
            ]
            
            test_users = []
            for user_data in test_users_data:
                user = User(**user_data)
                session.add(user)
                await session.flush()
                test_users.append(user)
            
            # Назначаем роли пользователям в новой таблице
            user_roles_map = {
                "user@example.com": "user",
                "moderator@example.com": "moderator",
                "admin@example.com": "admin", 
                "superuser@example.com": "superuser"
            }
            
            for user in test_users:
                role_name = user_roles_map.get(user.email)
                if role_name and role_name in roles:
                    user_role = UserRole(
                        user_id=user.id,
                        role_id=roles[role_name].id,
                        granted_by=user.id if user.email == "superuser@example.com" else None,
                        is_active=True
                    )
                    session.add(user_role)
            
            print("Тестовые пользователи созданы")
            
            await session.commit()
            
            print("\nБаза данных инициализирована!")
            print("\nСозданные тестовые аккаунты:")
            print("Пользователь: user@example.com / password123")
            print("Модератор: moderator@example.com / password123")
            print("Администратор: admin@example.com / password123")
            print("Суперпользователь: superuser@example.com / password123")
            print("\nСистема прав доступа настроена и готова к использованию!")
            
        except Exception as e:
            await session.rollback()
            print(f"Ошибка инициализации: {e}")
            raise
        finally:
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(init_test_data())