from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime

class ExpenseCreate(BaseModel):
    category: str = Field(..., description="rent / salary / utility / other")
    amount: float = Field(gt=0)
    date: Optional[datetime] = None
    description: Optional[str] = None

    @validator('date', pre=True)
    def empty_string_to_none(cls, v):
        if v == "" or v is None:
            return None
        return v

class ExpenseOut(BaseModel):
    id: int
    category: str
    amount: float
    date: datetime
    description: Optional[str]

    class Config:
        from_attributes = True