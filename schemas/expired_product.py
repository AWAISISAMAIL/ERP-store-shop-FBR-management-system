from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ExpiredProductOut(BaseModel):
    id: int
    batch_id: int
    product_id: int
    product_name: Optional[str] = ""
    batch_number: Optional[str] = ""
    expiry_date: datetime
    quantity_expired: int
    removed_by: int
    removed_date: datetime
    reason: Optional[str]

    class Config:
        from_attributes = True