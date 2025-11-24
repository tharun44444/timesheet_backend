from sqlalchemy import Column, Integer, ForeignKey, Date, Text, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
import enum
from app.models.base_mixin import SoftDeleteMixin


class LeaveStatusEnum(str, enum.Enum):
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"


class Leave(Base, SoftDeleteMixin):
    __tablename__ = "leaves"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    from_date = Column(Date, nullable=False)
    to_date = Column(Date, nullable=False)
    details = Column(Text, nullable=True)
    status = Column(Enum(LeaveStatusEnum), default=LeaveStatusEnum.PENDING, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="leaves")

    def __repr__(self):
        return (
            f"<Leave(id={self.id}, user_id={self.user_id}, "
            f"status='{self.status.value}', from_date={self.from_date}, to_date={self.to_date})>"
        )

    @property
    def username(self) -> str | None:
        if not self.user:
            return None

        if getattr(self.user, "username", None):
            return self.user.username

        full_name = f"{(self.user.first_name or '').strip()} {(self.user.last_name or '').strip()}".strip()
        return full_name if full_name else None
