# from sqlalchemy import Column, Integer, ForeignKey, DateTime, Date, Time, Text
# from sqlalchemy.orm import relationship
# from datetime import datetime
# from app.database import Base
# from app.models.base_mixin import SoftDeleteMixin


# class TimeSheet(Base, SoftDeleteMixin):
#     __tablename__ = "timesheets"

#     id = Column(Integer, primary_key=True, index=True)
#     project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
#     task_id = Column(Integer, ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True)
#     user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

#     date = Column(Date, nullable=True)
#     checkin = Column(Time, nullable=True)
#     checkout = Column(Time, nullable=True)
#     details_of_work = Column(Text, nullable=True)
#     created_at = Column(DateTime, default=datetime.utcnow)

#     user = relationship("User", back_populates="timesheets")
#     project = relationship("Project", back_populates="timesheets")
#     task = relationship("Task", back_populates="timesheets")

#     def __repr__(self):
#         return (
#             f"<TimeSheet(id={self.id}, user_id={self.user_id}, project_id={self.project_id}, "
#             f"task_id={self.task_id}, date={self.date})>"
#         )
        
#     @property
#     def username(self):
#         return f"{self.user.first_name} {self.user.last_name}".strip() if self.user else None

#     @property
#     def project_name(self):
#         return self.project.title if self.project else None

#     @property
#     def task_title(self):
#         return self.task.title if self.task else None


from sqlalchemy import Column, Integer, ForeignKey, DateTime, Date, Time, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
from app.models.base_mixin import SoftDeleteMixin


class TimeSheet(Base, SoftDeleteMixin):
    __tablename__ = "timesheets"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    task_id = Column(Integer, ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    date = Column(Date, nullable=True)
    checkin = Column(Time, nullable=True)
    checkout = Column(Time, nullable=True)
    details_of_work = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="timesheets")
    project = relationship("Project", back_populates="timesheets")
    task = relationship("Task", back_populates="timesheets")

    def __repr__(self):
        return (
            f"<TimeSheet(id={self.id}, user_id={self.user_id}, project_id={self.project_id}, "
            f"task_id={self.task_id}, date={self.date})>"
        )
