from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base, AuditMixin, SoftDeleteMixin

class Product(Base, AuditMixin, SoftDeleteMixin):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=True, nullable=False)  # lowercase
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    barcode = Column(String(50), nullable=True)
    pct_code = Column(String(50), nullable=True)  # FBR ke liye

    category = relationship("Category", backref="products")
    batches = relationship("Batch", back_populates="product")