from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from core.database import get_db
from core.deps import get_current_owner
from services.expired_service import ExpiredService
from schemas.expired_product import ExpiredProductOut
from models.expired_product import ExpiredProduct
from models.product import Product
from models.batch import Batch

router = APIRouter(prefix="/expired-products", tags=["Expired Products"])

@router.post("/remove-batch/{batch_id}")
def remove_expired_batch(
    batch_id: int,
    reason: str = Query(None, description="Reason for removal"),
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Owner manually removes an expired/empty batch and archives it."""
    service = ExpiredService(db)
    try:
        expired_entry = service.remove_expired_batch(batch_id, current_owner.id, reason)
        return {"detail": "Batch removed and archived", "expired_id": expired_entry.id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[ExpiredProductOut])
def list_expired_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """List all expired/archived products."""
    query = db.query(
        ExpiredProduct.id,
        ExpiredProduct.batch_id,
        ExpiredProduct.product_id,
        Product.name.label("product_name"),
        Batch.batch_number,
        ExpiredProduct.expiry_date,
        ExpiredProduct.quantity_expired,
        ExpiredProduct.removed_by,
        ExpiredProduct.removed_date,
        ExpiredProduct.reason
    ).join(Product, ExpiredProduct.product_id == Product.id, isouter=True)\
     .join(Batch, ExpiredProduct.batch_id == Batch.id, isouter=True)\
     .order_by(ExpiredProduct.removed_date.desc())

    results = query.offset(skip).limit(limit).all()
    return [ExpiredProductOut(
        id=r.id,
        batch_id=r.batch_id,
        product_id=r.product_id,
        product_name=r.product_name or "",
        batch_number=r.batch_number or "",
        expiry_date=r.expiry_date,
        quantity_expired=r.quantity_expired,
        removed_by=r.removed_by,
        removed_date=r.removed_date,
        reason=r.reason
    ) for r in results]