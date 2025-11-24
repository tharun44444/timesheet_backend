from sqlalchemy import Column, Integer, ForeignKey, Date, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
from app.models.base_mixin import SoftDeleteMixin


class ProjectAllocation(Base, SoftDeleteMixin):
    __tablename__ = "project_allocations"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="allocations")
    user = relationship("User", back_populates="allocations")

    def __repr__(self):
        return (
            f"<ProjectAllocation(id={self.id}, project_id={self.project_id}, "
            f"user_id={self.user_id}, start_date={self.start_date}, end_date={self.end_date})>"
        )
