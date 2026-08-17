from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from core.database import get_db
from core.deps import get_current_user
from schemas.sale_return import SaleReturnCreate, SaleReturnOut
from services.sale_return_service import SaleReturnService
from models.sale_return import SaleReturn

router = APIRouter(prefix="/returns", tags=["Returns"])

@router.post("/", response_model=SaleReturnOut, status_code=status.HTTP_201_CREATED)
def process_return(
    return_data: SaleReturnCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Process a return, exchange, or correction."""
    service = SaleReturnService(db)
    try:
        result = service.process_return(return_data, user_id=current_user.id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[SaleReturnOut])
def list_returns(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    sale_item_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """List all returns with optional filter by sale item."""
    query = db.query(SaleReturn)
    if sale_item_id:
        query = query.filter(SaleReturn.sale_item_id == sale_item_id)
    returns = query.order_by(SaleReturn.return_date.desc()).offset(skip).limit(limit).all()
    return returns