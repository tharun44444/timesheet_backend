from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional
from app.models.leave import LeaveStatusEnum


class LeaveBase(BaseModel):
    user_id: int
    username: Optional[str] = None
    from_date: date
    to_date: date
    details: Optional[str] = None
    status: Optional[LeaveStatusEnum] = LeaveStatusEnum.PENDING

    class Config:
        from_attributes = True


class LeaveCreate(LeaveBase):
    pass


class LeaveUpdate(BaseModel):
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    details: Optional[str] = None
    status: Optional[LeaveStatusEnum] = None


class LeaveResponse(LeaveBase):
    id: int
    is_active: bool = True
    created_at: datetime

    class Config:
        from_attributes = True
