from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime

class SalaryCreate(BaseModel):
    employee_id: int
    amount: float = Field(gt=0)
    payment_date: Optional[datetime] = None   # auto if empty
    notes: Optional[str] = None

    @validator('payment_date', pre=True)
    def empty_string_to_none(cls, v):
        if v == "" or v is None:
            return None
        return v

class SalaryOut(BaseModel):
    id: int
    employee_id: int
    amount: float
    payment_date: datetime
    notes: Optional[str]

    class Config:
        from_attributes = True