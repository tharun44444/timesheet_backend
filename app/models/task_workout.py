from sqlalchemy import Column, Integer, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
from app.models.base_mixin import SoftDeleteMixin


class TaskWorkOut(Base, SoftDeleteMixin):
    __tablename__ = "task_workouts"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    checkin = Column(DateTime, nullable=True)
    checkout = Column(DateTime, nullable=True)
    details_of_work = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    task = relationship("Task", back_populates="workouts")

    def __repr__(self):
        return (
            f"<TaskWorkOut(id={self.id}, task_id={self.task_id}, "
            f"checkin={self.checkin}, checkout={self.checkout})>"
        )
