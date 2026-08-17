from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class SaleReturnCreate(BaseModel):
    sale_item_id: int
    adjustment_type: str        # "return", "exchange", "correction"
    quantity_returned: int
    reason: Optional[str] = None
    refund_amount: Optional[float] = None

class SaleReturnOut(BaseModel):
    id: int
    sale_item_id: int
    adjustment_type: str
    quantity_returned: int
    reason: Optional[str]
    refund_amount: Optional[float]
    returned_by: int
    return_date: datetime

    class Config:
        from_attributes = True