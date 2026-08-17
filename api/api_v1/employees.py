from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from core.database import get_db
from core.deps import get_current_owner
from schemas.employee import EmployeeCreate, EmployeeOut
from services.auth_service import create_employee
from models.employee import Employee, EmployeeStatus

router = APIRouter(prefix="/employees", tags=["Employees"])

@router.post("/register", response_model=EmployeeOut, status_code=status.HTTP_201_CREATED)
def register_employee(
    emp_data: EmployeeCreate,
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Register a new employee (Owner only)."""
    try:
        employee, user = create_employee(db, emp_data, created_by=current_owner.id)
        return EmployeeOut(
            id=employee.id,
            user_id=user.id,
            username=user.username,
            full_name=user.full_name,
            phone=employee.phone,
            address=employee.address,
            status=employee.status,
            is_active=user.is_active
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{employee_id}/status", response_model=EmployeeOut)
def update_employee_status(
    employee_id: int,
    new_status: str = Query(..., regex="^(active|suspended|left)$"),
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Update employee status (Owner only). Allowed values: active, suspended, left."""
    emp = db.query(Employee).filter(Employee.id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    emp.status = EmployeeStatus(new_status)

    user = emp.user
    if new_status in ["suspended", "left"]:
        user.is_active = False
    else:
        user.is_active = True

    db.commit()
    db.refresh(emp)

    user_out = emp.user
    return EmployeeOut(
        id=emp.id,
        user_id=user_out.id,
        username=user_out.username,
        full_name=user_out.full_name,
        phone=emp.phone,
        address=emp.address,
        status=emp.status.value,
        is_active=user_out.is_active
    )


# ===== NEW LIST ENDPOINT =====
@router.get("/", response_model=List[EmployeeOut])
def list_employees(
    status_filter: Optional[str] = Query(None, description="Filter by status: active, suspended, left"),
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """List all employees with optional status filter."""
    query = db.query(Employee).join(Employee.user)
    if status_filter:
        if status_filter not in [s.value for s in EmployeeStatus]:
            raise HTTPException(status_code=400, detail="Invalid status. Allowed: active, suspended, left")
        query = query.filter(Employee.status == status_filter)
    
    employees = query.all()
    result = []
    for emp in employees:
        user = emp.user
        result.append(EmployeeOut(
            id=emp.id,
            user_id=user.id,
            username=user.username,
            full_name=user.full_name,
            phone=emp.phone,
            address=emp.address,
            status=emp.status.value,
            is_active=user.is_active
        ))
    return result