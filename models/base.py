from sqlalchemy import Column, Integer, DateTime, String, func, Boolean
from sqlalchemy.ext.declarative import declared_attr
from core.database import Base

class TimestampMixin:
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)

class AuditMixin(TimestampMixin):
    created_by = Column(Integer, nullable=True)
    updated_by = Column(Integer, nullable=True)
    deleted_by = Column(Integer, nullable=True)
    delete_reason = Column(String(255), nullable=True)

class SoftDeleteMixin:
    deleted_at = Column(DateTime, nullable=True)