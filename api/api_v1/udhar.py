from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from core.database import get_db
from core.deps import get_current_owner
from schemas.udhar import UdharCreate, UdharOut, UdharMarkPaid, UdharPaymentCreate
from services.udhar_service import UdharService

router = APIRouter(prefix="/udhar", tags=["Udhar"])

@router.post("/", response_model=UdharOut, status_code=status.HTTP_201_CREATED)
def create_udhar(
    udhar_data: UdharCreate,
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Record a new Udhar (credit) entry."""
    service = UdharService(db)
    return service.create(udhar_data, user_id=current_owner.id)

@router.get("/", response_model=List[UdharOut])
def list_udhar(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    status: Optional[str] = Query(None, description="Filter by status: pending / paid"),
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """List all Udhar entries (paginated, optional status filter)."""
    service = UdharService(db)
    return service.list_all(skip=skip, limit=limit, status=status)

@router.get("/{udhar_id}", response_model=UdharOut)
def get_udhar(
    udhar_id: int,
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Get single Udhar details with all payments."""
    service = UdharService(db)
    try:
        return service.get_by_id(udhar_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/{udhar_id}/payment", response_model=UdharOut)
def add_partial_payment(
    udhar_id: int,
    payment_data: UdharPaymentCreate,
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """
    Add a partial payment towards an Udhar.
    Amount must be positive and <= remaining amount.
    """
    service = UdharService(db)
    try:
        return service.add_payment(udhar_id, payment_data, user_id=current_owner.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/{udhar_id}/mark-paid", response_model=UdharOut)
def mark_udhar_paid(
    udhar_id: int,
    paid_info: UdharMarkPaid = UdharMarkPaid(),
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Mark an Udhar as fully paid (shortcut – pays remaining amount)."""
    service = UdharService(db)
    try:
        return service.mark_as_paid(
            udhar_id=udhar_id,
            paid_date=paid_info.paid_date,
            user_id=current_owner.id
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))