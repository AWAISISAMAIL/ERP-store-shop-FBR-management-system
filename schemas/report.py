from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ReportRequest(BaseModel):
    report_type: str                    # "sales", "inventory", "expenses", "employees", "expiry", "udhar"
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    export_format: str = "pdf"          # "pdf" ya "excel"