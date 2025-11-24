from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class UserBase(BaseModel):
    username: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: EmailStr
    user_group_name: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    user_group_name: Optional[str] = None


class UserResponse(UserBase):
    id: int
    user_group_id: Optional[int] = None
    last_login: Optional[datetime] = None
    date_joined: Optional[datetime] = None
    is_active: bool = True

    class Config:
        from_attributes = True
