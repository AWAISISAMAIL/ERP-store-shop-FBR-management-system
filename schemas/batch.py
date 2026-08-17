from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class BatchAdd(BaseModel):
    product_id: int
    batch_number: Optional[str] = None
    buying_price: float
    quantity: int
    expiry_date: datetime

class BatchOut(BaseModel):
    id: int
    product_id: int
    product_name: str   # <-- NEW
    batch_number: str
    buying_price: float
    quantity_remaining: int
    expiry_date: datetime
    received_date: datetime

    class Config:
        from_attributes = True