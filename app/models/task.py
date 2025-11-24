from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text, Enum
from sqlalchemy.orm import relationship, Session
from datetime import datetime
from app.database import Base
from app.models.enums import PriorityEnum, TaskProgressEnum
from app.models.base_mixin import SoftDeleteMixin


class Task(Base, SoftDeleteMixin):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    identifier = Column(String(255), unique=True, nullable=False)

    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    title = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    reference_image = Column(String, nullable=True)
    planned_duration_hours = Column(Integer, nullable=True)
    planned_duration_minutes = Column(Integer, nullable=True)

    priority = Column(Enum(PriorityEnum), default=PriorityEnum.LOW, nullable=False)
    progress = Column(Enum(TaskProgressEnum), default=TaskProgressEnum.PENDING, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="tasks")
    user = relationship("User", back_populates="tasks")
    workouts = relationship("TaskWorkOut", back_populates="task", cascade="all, delete-orphan")
    timesheets = relationship("TimeSheet", back_populates="task")

    def generate_identifier(self, db: Session):
        last_task = db.query(Task).order_by(Task.id.desc()).first()
        next_number = 1 if not last_task else last_task.id + 1
        return f"TASK{next_number:03d}"

    def task_consumption(self, db: Session):
        from app.models.task_workout import TaskWorkOut
        total_seconds = 0
        workouts = db.query(TaskWorkOut).filter(TaskWorkOut.task_id == self.id).all()
        for workout in workouts:
            if workout.checkin and workout.checkout:
                duration = workout.checkout - workout.checkin
                total_seconds += duration.total_seconds()
        return {
            "total_hours": int(total_seconds // 3600),
            "total_minutes": int((total_seconds % 3600) // 60),
        }

    def overdue_consumption(self, db: Session):
        from app.models.task_workout import TaskWorkOut
        if not (self.planned_duration_hours or self.planned_duration_minutes):
            return {"overdue_hours": 0, "overdue_minutes": 0}

        consumed_total_seconds = 0
        workouts = db.query(TaskWorkOut).filter(TaskWorkOut.task_id == self.id).all()
        for workout in workouts:
            if workout.checkin and workout.checkout:
                duration = workout.checkout - workout.checkin
                consumed_total_seconds += duration.total_seconds()

        allocated_total_seconds = (
            (self.planned_duration_hours or 0) * 3600
            + (self.planned_duration_minutes or 0) * 60
        )
        overdue_total_seconds = consumed_total_seconds - allocated_total_seconds
        return {
            "overdue_hours": int(overdue_total_seconds // 3600),
            "overdue_minutes": int((overdue_total_seconds % 3600) // 60),
        }
