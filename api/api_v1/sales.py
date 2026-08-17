from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List
from core.database import get_db
from core.deps import get_current_user, get_current_owner
from schemas.sale import SaleCreate, SaleOut
from services.sale_service import SaleService
from utils.pdf_excel import generate_invoice_pdf

router = APIRouter(prefix="/sales", tags=["Sales"])

@router.post("/", response_model=SaleOut, status_code=status.HTTP_201_CREATED)
def create_sale(
    sale_data: SaleCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    service = SaleService(db)
    try:
        sale = service.create_sale(sale_data, user_id=current_user.id)
        return sale
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[SaleOut])
def list_sales(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    service = SaleService(db)
    sales = service.sale_repo.get_multi(
        skip=skip,
        limit=limit,
        order_by=service.sale_repo.model.sale_date.desc()
    )
    return sales

@router.get("/{sale_id}", response_model=SaleOut)
def get_sale(
    sale_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    service = SaleService(db)
    sale = service.sale_repo.get(sale_id)
    if not sale:
        raise HTTPException(status_code=404, detail="Sale not found")
    return sale

@router.put("/{sale_id}/cancel", response_model=SaleOut)
def cancel_sale(
    sale_id: int,
    reason: str = Query(None),
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    service = SaleService(db)
    try:
        sale = service.cancel_sale(sale_id, current_owner.id, reason)
        return sale
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

# ===== NEW INVOICE PDF DOWNLOAD =====
@router.get("/{sale_id}/invoice/pdf")
def download_invoice_pdf(
    sale_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Download a PDF invoice for the given sale."""
    service = SaleService(db)
    sale = service.sale_repo.get(sale_id)
    if not sale:
        raise HTTPException(status_code=404, detail="Sale not found")
    if sale.invoice_status != "active":
        raise HTTPException(status_code=400, detail="Only active invoices can be downloaded")
    pdf_bytes = generate_invoice_pdf(sale)
    return StreamingResponse(
        iter([pdf_bytes]),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={sale.invoice_number}.pdf"}
    )