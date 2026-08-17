from pydantic import BaseModel
from typing import Optional

class EmployeeCreate(BaseModel):
    username: str
    password: str
    full_name: str
    phone: Optional[str] = None
    address: Optional[str] = None
    role: str = "employee"  # fixed

class EmployeeOut(BaseModel):
    id: int                     # employee id (profile id)
    user_id: int
    username: str
    full_name: str
    phone: Optional[str]
    address: Optional[str]
    status: str
    is_active: bool

    class Config:
        from_attributes = True