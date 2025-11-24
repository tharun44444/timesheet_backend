from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ProjectBase(BaseModel):
    name: str
    company_id: Optional[int] = None


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    company_id: Optional[int] = None


class ProjectRead(ProjectBase):
    id: int
    created_at: datetime
    is_active: bool = True

    class Config:
        from_attributes = True
