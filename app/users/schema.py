# -*- coding: utf-8 -*-
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator
from app.users.model import Roles

class RegistrationRequest(BaseModel):
    first_name : str
    last_name : str
    email : EmailStr
    password : str = Field(..., min_length=1, max_length=72)

    @field_validator('password')
    @classmethod
    def validate_password_length(cls, v):
        if len(v.encode('utf-8')) > 72:
            raise ValueError('Пароль слишком длинный (максимум 72 байта)')
        return v

class RegistrationResponse(BaseModel):
    message: str
    email: EmailStr

class AuthorizationRequest(BaseModel):
    email : EmailStr
    password : str = Field(..., min_length=1, max_length=72)
    
    @field_validator('password')
    @classmethod
    def validate_password_length(cls, v):
        if len(v.encode('utf-8')) > 72:
            raise ValueError('Пароль слишком длинный (максимум 72 байта)')
        return v
    
class AuthorizationResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserProfileResponse(BaseModel):
    id: int
    email: EmailStr
    first_name: str
    last_name: str
    role: str
    is_active: bool
    created_at: datetime

class UpdateRoleRequest(BaseModel):
    user_id: int
    new_role: Roles

class UpdateProfileRequest(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None

class UpdateProfileResponse(BaseModel):
    message: str
    user: UserProfileResponse

class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=72)
    new_password: str = Field(..., min_length=1, max_length=72)
    
    @field_validator('current_password')
    @classmethod  
    def validate_current_password_length(cls, v):
        if len(v.encode('utf-8')) > 72:
            raise ValueError('Текущий пароль слишком длинный (максимум 72 байта)')
        return v

    @field_validator('new_password')
    @classmethod
    def validate_new_password_length(cls, v):
        if len(v.encode('utf-8')) > 72:
            raise ValueError('Новый пароль слишком длинный (максимум 72 байта)')
        return v

class LogoutResponse(BaseModel):
    message: str

class DeleteUserResponse(BaseModel):
    message: str
    deleted_user_email: EmailStr