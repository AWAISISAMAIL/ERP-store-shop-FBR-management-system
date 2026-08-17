from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from core.database import get_db
from core.deps import get_current_owner, get_current_user
from schemas.category import CategoryCreate, CategoryUpdate, CategoryOut
from services.category_service import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.get("/", response_model=List[CategoryOut])
def list_categories(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """List all active categories."""
    service = CategoryService(db)
    categories = service.get_all(skip=skip, limit=limit)
    return categories

@router.post("/", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(
    cat_in: CategoryCreate,
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Create a new category (owner only)."""
    service = CategoryService(db)
    try:
        category = service.create(
            name=cat_in.name,
            description=cat_in.description,
            user_id=current_owner.id
        )
        return category
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/{category_id}", response_model=CategoryOut)
def update_category(
    category_id: int,
    cat_in: CategoryUpdate,
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Update a category (owner only)."""
    service = CategoryService(db)
    try:
        category = service.update(
            category_id=category_id,
            name=cat_in.name,
            description=cat_in.description,
            user_id=current_owner.id
        )
        return category
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{category_id}", response_model=CategoryOut)
def delete_category(
    category_id: int,
    reason: str = Query(None, description="Reason for deletion"),
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Soft‑delete a category (owner only)."""
    service = CategoryService(db)
    deleted = service.delete(
        category_id=category_id,
        user_id=current_owner.id,
        reason=reason
    )
    if not deleted:
        raise HTTPException(status_code=404, detail="Category not found")
    return deleted