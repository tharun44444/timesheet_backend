from pydantic import BaseModel, EmailStr
from typing import Optional


class Token(BaseModel):
    status: str = "success"
    message: str = "Login successful"
    access_token: str
    token_type: str = "bearer"
    user_id: Optional[int] = None
    access_id: Optional[int] = None
    access_name: Optional[str] = None
    email: Optional[EmailStr] = None
