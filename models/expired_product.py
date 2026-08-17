from sqlalchemy import Column, Integer, DateTime, ForeignKey, String
from models.base import Base, AuditMixin

class ExpiredProduct(Base, AuditMixin):
    __tablename__ = "expired_products"
    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(Integer, ForeignKey("batches.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    expiry_date = Column(DateTime, nullable=False)
    quantity_expired = Column(Integer, nullable=False)
    removed_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    removed_date = Column(DateTime, nullable=False)
    reason = Column(String(255), nullable=True)