from sqlalchemy import Column, Integer, String, DateTime, Text
from models.base import Base
from datetime import datetime

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    table_name = Column(String(100), nullable=False)
    record_id = Column(Integer, nullable=False)
    field_name = Column(String(100), nullable=True)
    old_value = Column(Text, nullable=True)   # JSON string
    new_value = Column(Text, nullable=True)
    changed_by = Column(Integer, nullable=False)
    changed_at = Column(DateTime, default=datetime.utcnow)
    reason = Column(String(255), nullable=True)