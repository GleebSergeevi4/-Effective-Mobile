# -*- coding: utf-8 -*-
def can_modify_role(current_role: str, target_role: str) -> bool:
    if current_role == 'superuser':
        return True
    elif current_role == 'admin':
        return target_role in ['user', 'admin']
    else:
        return False

def has_admin_rights(role: str) -> bool:
    """Проверяет есть ли у роли админские права"""
    return role in ['admin', 'superuser']

def has_superuser_rights(role: str) -> bool:
    """Проверяет есть ли у роли права суперпользователя"""
    return role == 'superuser'