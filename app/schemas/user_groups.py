from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class UserGroupBase(BaseModel):
    name: str


class UserGroupCreate(UserGroupBase):
    pass


class UserGroupUpdate(BaseModel):
    name: Optional[str] = None


class UserGroupRead(UserGroupBase):
    id: int
    is_active: bool = True
    created_at: datetime

    class Config:
        from_attributes = True
