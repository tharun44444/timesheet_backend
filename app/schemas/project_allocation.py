from pydantic import BaseModel
from datetime import datetime, date
from typing import Optional


class ProjectAllocationBase(BaseModel):
    project_id: Optional[int] = None
    user_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class ProjectAllocationCreate(ProjectAllocationBase):
    pass


class ProjectAllocationUpdate(BaseModel):
    project_id: Optional[int] = None
    user_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class ProjectAllocationResponse(ProjectAllocationBase):
    id: int
    created_at: datetime
    is_active: bool = True

    class Config:
        from_attributes = True
