from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class CompanyBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Company name")


class CompanyCreate(CompanyBase):
    pass


class CompanyUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=255, description="Updated company name")


class CompanyRead(CompanyBase):
    id: int
    is_active: bool = True
    created_at: datetime

    class Config:
        from_attributes = True
