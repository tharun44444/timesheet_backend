from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CompanyUserBase(BaseModel):
    company_id: Optional[int] = None
    user_id: Optional[int] = None


class CompanyUserCreate(CompanyUserBase):
    pass


class CompanyUserUpdate(BaseModel):
    company_id: Optional[int] = None
    user_id: Optional[int] = None


class CompanyUserRead(CompanyUserBase):
    id: int
    is_active: bool = True
    created_at: datetime

    class Config:
        from_attributes = True
