from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Numeric
from models.base import Base, AuditMixin

class Salary(Base, AuditMixin):
    __tablename__ = "salaries"
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    amount = Column(Numeric(10,2), nullable=False)
    payment_date = Column(DateTime, nullable=False)
    notes = Column(String(255), nullable=True)