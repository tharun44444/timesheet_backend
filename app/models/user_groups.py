from sqlalchemy import Column, Integer, String, Boolean, DateTime
from datetime import datetime
from app.database import Base
from sqlalchemy.orm import relationship
from app.models.base_mixin import SoftDeleteMixin


class UserGroup(Base, SoftDeleteMixin):
    __tablename__ = "user_groups"  

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    users = relationship("User", back_populates="user_group", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<UserGroups(name='{self.name}')>"
