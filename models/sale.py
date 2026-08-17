from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Numeric, Enum as SQLEnum
from sqlalchemy.orm import relationship
from models.base import Base, AuditMixin
import enum

class InvoiceStatus(str, enum.Enum):
    active = "active"
    cancelled = "cancelled"

class Sale(Base, AuditMixin):
    __tablename__ = "sales"
    id = Column(Integer, primary_key=True, index=True)
    invoice_number = Column(String(50), unique=True, nullable=False, index=True)
    customer_name = Column(String(100), nullable=True)
    total_amount = Column(Numeric(12,2), nullable=False)
    sale_date = Column(DateTime, nullable=False)
    invoice_status = Column(SQLEnum(InvoiceStatus), default=InvoiceStatus.active)
    cancelled_at = Column(DateTime, nullable=True)
    cancelled_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    cancel_reason = Column(String(255), nullable=True)

    items = relationship("SaleItem", back_populates="sale")