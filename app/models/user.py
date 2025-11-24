from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
from app.models.base_mixin import SoftDeleteMixin
from app.models.user_groups import UserGroup


class User(Base, SoftDeleteMixin):
    __tablename__ = "users"
    __allow_unmapped__ = True

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(150), unique=True, nullable=False)
    first_name = Column(String(150), nullable=True)
    last_name = Column(String(150), nullable=True)
    email = Column(String(254), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)

    user_group_id = Column(Integer, ForeignKey("user_groups.id"), nullable=True)
    last_login = Column(DateTime, nullable=True)
    date_joined = Column(DateTime, default=datetime.utcnow)

    user_group = relationship("UserGroup", back_populates="users")

    leaves = relationship("Leave", back_populates="user", cascade="all, delete-orphan")
    allocations = relationship("ProjectAllocation", back_populates="user", cascade="all, delete-orphan")
    timesheets = relationship("TimeSheet", back_populates="user", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="user", cascade="all, delete-orphan")
    company_users = relationship("CompanyUser", back_populates="user", cascade="all, delete-orphan")
    companies = relationship("Company", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(username='{self.username}', user_group_id={self.user_group_id})>"

    @property
    def user_group_name(self) -> str | None:
        return self.user_group.name if self.user_group else None
