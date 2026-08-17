from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from core.database import get_db
from core.deps import get_current_owner
from schemas.report import ReportRequest
from services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.post("/")
def generate_report(
    report_request: ReportRequest,
    db: Session = Depends(get_db),
    current_owner = Depends(get_current_owner)
):
    """
    Generate a PDF or Excel report.
    Supported types: sales, inventory, expenses, employees, expiry.
    Date range optional – leave empty for all data.
    """
    service = ReportService(db)
    try:
        file_bytes, media_type, filename = service.generate_report_file(
            report_type=report_request.report_type,
            start_date=report_request.start_date,
            end_date=report_request.end_date,
            export_format=report_request.export_format
        )
        return StreamingResponse(
            iter([file_bytes]),
            media_type=media_type,
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))