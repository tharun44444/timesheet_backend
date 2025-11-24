from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class TaskWorkOutBase(BaseModel):
    task_id: int
    checkin: Optional[datetime] = None
    checkout: Optional[datetime] = None
    details_of_work: Optional[str] = None


class TaskWorkOutCreate(TaskWorkOutBase):
    pass


class TaskWorkOutUpdate(BaseModel):
    checkin: Optional[datetime] = None
    checkout: Optional[datetime] = None
    details_of_work: Optional[str] = None


class TaskWorkOutResponse(TaskWorkOutBase):
    id: int
    created_at: datetime
    is_active: bool = True

    class Config:
        from_attributes = True
