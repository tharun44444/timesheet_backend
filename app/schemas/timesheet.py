# from pydantic import BaseModel
# from typing import Optional
# import datetime


# class TimeSheetBase(BaseModel):
#     project_id: Optional[int] = None
#     task_id: Optional[int] = None
#     user_id: Optional[int] = None
#     date: Optional[datetime.date] = None
#     checkin: Optional[datetime.time] = None
#     checkout: Optional[datetime.time] = None
#     details_of_work: Optional[str] = None

#     model_config = {
#         "arbitrary_types_allowed": True,
#     }


# class TimeSheetCreate(TimeSheetBase):
#     pass


# class TimeSheetUpdate(BaseModel):
#     checkin: Optional[datetime.time] = None
#     checkout: Optional[datetime.time] = None
#     details_of_work: Optional[str] = None

#     model_config = {
#         "arbitrary_types_allowed": True,
#     }

# class TimeSheetRead(BaseModel):
#     # 🏁 These six always come first
#     user_id: int
#     username: Optional[str] = None
#     project_id: Optional[int] = None
#     project_name: Optional[str] = None
#     task_id: Optional[int] = None
#     task_title: Optional[str] = None

#     # 🧾 Then all other existing fields
#     date: Optional[datetime.date] = None
#     checkin: Optional[datetime.time] = None
#     checkout: Optional[datetime.time] = None
#     details_of_work: Optional[str] = None
#     is_active: bool = True
#     created_at: Optional[datetime.datetime] = None

#     model_config = {
#         "arbitrary_types_allowed": True,
#         "from_attributes": True,
#     }



from pydantic import BaseModel
from typing import Optional
import datetime


class TimeSheetBase(BaseModel):
    # 🧩 First six fields (optional)
    user_id: Optional[int] = None
    username: Optional[str] = None
    project_id: Optional[int] = None
    project_name: Optional[str] = None
    task_id: Optional[int] = None
    task_title: Optional[str] = None

    # 🕒 Next four fields (required/optional based on use)
    date: Optional[datetime.date] = None
    checkin: Optional[datetime.time] = None
    checkout: Optional[datetime.time] = None
    details_of_work: Optional[str] = None

    model_config = {
        "arbitrary_types_allowed": True,
        "from_attributes": True,  # Allows ORM models with relationships
    }


class TimeSheetCreate(TimeSheetBase):
    """Schema for creating a new timesheet entry."""
    pass


class TimeSheetUpdate(BaseModel):
    """Schema for updating a timesheet."""
    date: Optional[datetime.date] = None
    checkin: Optional[datetime.time] = None
    checkout: Optional[datetime.time] = None
    details_of_work: Optional[str] = None

    model_config = {
        "arbitrary_types_allowed": True,
    }


class TimeSheetRead(TimeSheetBase):
    """Schema for reading timesheet responses."""
    id: int
    is_active: bool = True
    created_at: Optional[datetime.datetime] = None

    model_config = {
        "arbitrary_types_allowed": True,
        "from_attributes": True,
    }
