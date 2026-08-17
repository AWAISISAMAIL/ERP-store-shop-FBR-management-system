from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from core.database import get_db
from core.deps import get_current_owner
from schemas.salary import SalaryCreate, SalaryOut
from services.salary_service import SalaryService

router = APIRouter(prefix="/salaries", tags=["Salaries"])

@router.post("/", response_model=SalaryOut, status_code=status.HTTP_201_CREATED)
def create_salary(
    sal_data: SalaryCreate,
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Record a salary payment to an employee (Owner only)."""
    service = SalaryService(db)
    return service.create(sal_data, user_id=current_owner.id)

@router.get("/", response_model=List[SalaryOut])
def list_salaries(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """List salary payments (paginated)."""
    service = SalaryService(db)
    return service.list_all(skip=skip, limit=limit)