from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Numeric, Enum as SQLEnum
from sqlalchemy.orm import relationship
from models.base import Base, AuditMixin
import enum

class AdjustmentType(str, enum.Enum):
    return_item = "return"
    exchange = "exchange"
    correction = "correction"

class SaleReturn(Base, AuditMixin):
    __tablename__ = "sale_returns"
    id = Column(Integer, primary_key=True, index=True)
    sale_item_id = Column(Integer, ForeignKey("sale_items.id"), nullable=False)
    adjustment_type = Column(SQLEnum(AdjustmentType), nullable=False)
    quantity_returned = Column(Integer, nullable=False)
    reason = Column(String(255), nullable=True)
    refund_amount = Column(Numeric(10,2), nullable=True)
    returned_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    return_date = Column(DateTime, nullable=False)

    sale_item = relationship("SaleItem", back_populates="returns")