from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime

class UdharPaymentCreate(BaseModel):
    amount: float = Field(gt=0, description="Payment amount must be positive")
    payment_date: Optional[datetime] = None
    notes: Optional[str] = None

    @validator('payment_date', pre=True)
    def empty_string_to_none(cls, v):
        if v == "" or v is None:
            return None
        return v

class UdharPaymentOut(BaseModel):
    id: int
    amount: float
    payment_date: datetime
    notes: Optional[str]

    class Config:
        from_attributes = True

class UdharCreate(BaseModel):
    customer_name: str
    amount: float = Field(gt=0)
    date: Optional[datetime] = None
    notes: Optional[str] = None
    sale_id: Optional[int] = None

    @validator('date', pre=True)
    def empty_string_to_none(cls, v):
        if v == "" or v is None:
            return None
        return v

class UdharOut(BaseModel):
    id: int
    customer_name: str
    amount: float
    remaining_amount: float
    date: datetime
    status: str
    paid_date: Optional[datetime]
    notes: Optional[str]
    sale_id: Optional[int]
    payments: List[UdharPaymentOut] = []

    class Config:
        from_attributes = True

class UdharMarkPaid(BaseModel):
    paid_date: Optional[datetime] = None

    @validator('paid_date', pre=True)
    def empty_string_to_none(cls, v):
        if v == "" or v is None:
            return None
        return v