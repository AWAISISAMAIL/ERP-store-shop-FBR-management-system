from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from core.database import get_db
from core.deps import get_current_owner
from schemas.expense import ExpenseCreate, ExpenseOut
from services.expense_service import ExpenseService

router = APIRouter(prefix="/expenses", tags=["Expenses"])

@router.post("/", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED)
def create_expense(
    exp_data: ExpenseCreate,
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Record a new expense (Owner only)."""
    service = ExpenseService(db)
    return service.create(exp_data, user_id=current_owner.id)

@router.get("/", response_model=List[ExpenseOut])
def list_expenses(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """List expenses (paginated)."""
    service = ExpenseService(db)
    return service.list_all(skip=skip, limit=limit)