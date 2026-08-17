from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class SaleItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, description="Quantity must be greater than 0")
    selling_price: float = Field(gt=0, description="Selling price per unit")

class SaleCreate(BaseModel):
    customer_name: Optional[str] = None
    items: List[SaleItemCreate]

class SaleItemOut(BaseModel):
    id: int
    product_name_snapshot: str
    selling_price_snapshot: float
    purchase_price_snapshot: float
    batch_number_snapshot: str
    expiry_date_snapshot: datetime
    quantity: int

    class Config:
        from_attributes = True

class SaleOut(BaseModel):
    id: int
    invoice_number: str
    customer_name: Optional[str]
    total_amount: float
    sale_date: datetime
    invoice_status: str
    items: List[SaleItemOut] = []

    class Config:
        from_attributes = True