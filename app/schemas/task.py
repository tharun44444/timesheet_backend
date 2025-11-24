from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.enums import PriorityEnum, TaskProgressEnum


class TaskBase(BaseModel):
    project_id: Optional[int] = None
    user_id: Optional[int] = None
    title: Optional[str] = None
    description: Optional[str] = None
    reference_image: Optional[str] = None
    planned_duration_hours: Optional[int] = None
    planned_duration_minutes: Optional[int] = None
    priority: Optional[PriorityEnum] = PriorityEnum.LOW


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    reference_image: Optional[str] = None
    planned_duration_hours: Optional[int] = None
    planned_duration_minutes: Optional[int] = None
    priority: Optional[PriorityEnum] = None
    progress: Optional[TaskProgressEnum] = None 
    is_active: Optional[bool] = None


class TaskRead(BaseModel):
    id: int
    identifier: str
    project_id: Optional[int]
    user_id: Optional[int]
    title: Optional[str]
    description: Optional[str]
    reference_image: Optional[str]
    planned_duration_hours: Optional[int]
    planned_duration_minutes: Optional[int]
    priority: PriorityEnum
    progress: TaskProgressEnum
    is_active: bool
    created_at: datetime
    consumed_duration: Optional[str] = None
    overdue_duration: Optional[str] = None

    class Config:
        from_attributes = True


class TaskSummary(BaseModel):
    task_id: int
    title: str
    planned_duration: str
    consumed_duration: str
    overdue_duration: str

class TaskStatusUpdate(BaseModel):
    progress: TaskProgressEnum

