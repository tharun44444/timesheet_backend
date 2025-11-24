import enum
from enum import Enum


class CaseInsensitiveEnum(str, enum.Enum):
    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            for member in cls:
                if member.value.lower() == value.lower():
                    return member
        return None


class StatusEnum(CaseInsensitiveEnum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"


class PriorityEnum(CaseInsensitiveEnum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class ProgressEnum(CaseInsensitiveEnum):
    PENDING = "Pending"
    REVIEW = "Review"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    REWORK = "Rework"
    REWORK_APPROVED = "ReworkApproved"


class TaskProgressEnum(CaseInsensitiveEnum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    REJECTED = "REJECTED"


class UserRole(CaseInsensitiveEnum):
    ADMIN = "admin"
    STAFF = "staff"
    COMPANY = "company"
