from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from core.database import get_db
from core.deps import get_current_owner
from schemas.batch import BatchOut
from models.batch import Batch
from models.product import Product

router = APIRouter(prefix="/batches", tags=["Batches"])

@router.get("/", response_model=List[BatchOut])
def list_batches(
    product_id: Optional[int] = Query(None, description="Filter by product ID"),
    order_by: str = Query("received_date", regex="^(received_date|expiry_date)$", description="Sort: received_date (newest first) or expiry_date (nearest first)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """List batches with product name. Use order_by=expiry_date to see nearest expiry first."""
    query = db.query(
        Batch.id,
        Batch.product_id,
        Product.name.label("product_name"),
        Batch.batch_number,
        Batch.buying_price,
        Batch.quantity_remaining,
        Batch.expiry_date,
        Batch.received_date
    ).join(Product, Batch.product_id == Product.id, isouter=False)  # product always exists
    # Exclude soft‑deleted products (if any) and empty batches? show all batches even empty.
    if product_id:
        query = query.filter(Batch.product_id == product_id)
    
    if order_by == "expiry_date":
        query = query.order_by(Batch.expiry_date.asc())
    else:
        query = query.order_by(Batch.received_date.desc())
    
    batches = query.offset(skip).limit(limit).all()
    
    # Manually create response objects
    result = []
    for b in batches:
        result.append(BatchOut(
            id=b.id,
            product_id=b.product_id,
            product_name=b.product_name,
            batch_number=b.batch_number,
            buying_price=float(b.buying_price),
            quantity_remaining=b.quantity_remaining,
            expiry_date=b.expiry_date,
            received_date=b.received_date
        ))
    return result