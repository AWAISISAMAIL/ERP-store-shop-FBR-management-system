from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum as SQLEnum
from models.base import Base, AuditMixin
import enum

class MovementType(str, enum.Enum):
    purchase = "PURCHASE"
    sale = "SALE"
    return_item = "RETURN"
    expired = "EXPIRED"
    manual_adjustment = "MANUAL_ADJUSTMENT"
    cancellation = "CANCELLATION"

class StockMovement(Base, AuditMixin):
    __tablename__ = "stock_movements"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    batch_id = Column(Integer, ForeignKey("batches.id"), nullable=False)
    movement_type = Column(SQLEnum(MovementType), nullable=False)
    quantity_change = Column(Integer, nullable=False)   # positive for addition, negative for deduction
    reference_type = Column(String(50), nullable=True)   # e.g., 'sale', 'purchase_order'
    reference_id = Column(Integer, nullable=True)
    notes = Column(String(255), nullable=True)