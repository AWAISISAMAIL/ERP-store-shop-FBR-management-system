from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Numeric
from sqlalchemy.orm import relationship
from models.base import Base

class SaleItem(Base):
    __tablename__ = "sale_items"
    id = Column(Integer, primary_key=True, index=True)
    sale_id = Column(Integer, ForeignKey("sales.id"), nullable=False)
    batch_id = Column(Integer, ForeignKey("batches.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    # Snapshots
    product_name_snapshot = Column(String(150), nullable=False)
    selling_price_snapshot = Column(Numeric(10,2), nullable=False)
    purchase_price_snapshot = Column(Numeric(10,2), nullable=False)
    batch_number_snapshot = Column(String(100), nullable=False)
    expiry_date_snapshot = Column(DateTime, nullable=False)

    sale = relationship("Sale", back_populates="items")
    batch = relationship("Batch")
    returns = relationship("SaleReturn", back_populates="sale_item")