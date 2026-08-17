from datetime import datetime
from sqlalchemy.orm import Session
from models.sale import Sale

def generate_invoice_number(db: Session) -> str:
    """Generate unique invoice number: INV-YYYYMMDD-XXXX"""
    today = datetime.utcnow().strftime("%Y%m%d")
    # Count today's invoices
    count = db.query(Sale).filter(
        Sale.invoice_number.like(f"INV-{today}-%")
    ).count()
    # Increment and pad with zeros
    next_num = str(count + 1).zfill(4)
    return f"INV-{today}-{next_num}"