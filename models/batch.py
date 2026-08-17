from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Numeric
from sqlalchemy.orm import relationship
from models.base import Base, AuditMixin
from datetime import datetime

class Batch(Base, AuditMixin):
    __tablename__ = "batches"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    batch_number = Column(String(100), nullable=False)
    buying_price = Column(Numeric(10,2), nullable=False)
    quantity_remaining = Column(Integer, nullable=False, default=0)
    expiry_date = Column(DateTime, nullable=False)
    received_date = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="batches")