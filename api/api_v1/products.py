from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from sqlalchemy import func
from core.database import get_db
from core.deps import get_current_owner
from schemas.product import ProductCreate, ProductOut, ProductListItem
from schemas.batch import BatchAdd
from services.product_service import ProductService
from models.product import Product
from models.category import Category
from models.batch import Batch

router = APIRouter(prefix="/products", tags=["Products"])

@router.post("/", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(
    prod_data: ProductCreate,
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Create a new product with its first batch (Owner only)."""
    service = ProductService(db)
    try:
        product, batch = service.create_product_with_batch(prod_data, user_id=current_owner.id)
        return product
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[ProductListItem])
def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    search: Optional[str] = Query(None, description="Search by product name (partial match)"),
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """List active products with category name and total stock."""
    # Base query joining category
    query = db.query(
        Product.id,
        Product.name,
        Category.name.label("category_name"),
        Product.barcode,
        func.coalesce(func.sum(Batch.quantity_remaining), 0).label("total_stock")
    ).join(Category, Product.category_id == Category.id, isouter=True)\
     .outerjoin(Batch, Batch.product_id == Product.id)\
     .filter(Product.deleted_at == None)

    if search:
        query = query.filter(Product.name.ilike(f"%{search.lower().strip()}%"))
    if category_id:
        query = query.filter(Product.category_id == category_id)

    query = query.group_by(Product.id, Category.name)
    query = query.order_by(Product.name)

    results = query.offset(skip).limit(limit).all()
    # Convert to list of ProductListItem
    items = []
    for row in results:
        items.append(ProductListItem(
            id=row.id,
            name=row.name,
            category_name=row.category_name or "",
            barcode=row.barcode or "",
            total_stock=row.total_stock
        ))
    return items

@router.post("/{product_id}/restock", response_model=dict, status_code=status.HTTP_201_CREATED)
def restock_product(
    product_id: int,
    batch_data: BatchAdd,
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """Add a new batch to an existing product (restock)."""
    service = ProductService(db)
    try:
        batch = service.add_batch_to_product(
            product_id=product_id,
            batch_data=batch_data,
            user_id=current_owner.id
        )
        return {"message": "Batch added successfully", "batch_id": batch.id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))