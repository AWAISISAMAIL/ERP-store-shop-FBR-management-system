from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ProductCreate(BaseModel):
    name: str
    category_id: int
    barcode: Optional[str] = None
    pct_code: Optional[str] = None
    batch_number: Optional[str] = None
    buying_price: float
    quantity: int
    expiry_date: datetime

class ProductOut(BaseModel):
    id: int
    name: str
    category_id: int
    barcode: Optional[str]
    pct_code: Optional[str]

    class Config:
        from_attributes = True

# New enriched schema for list view
class ProductListItem(BaseModel):
    id: int
    name: str
    category_name: Optional[str] = ""
    barcode: Optional[str] = ""
    total_stock: int = 0

    class Config:
        from_attributes = True