from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Numeric
from models.base import Base, AuditMixin

class Expense(Base, AuditMixin):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(50), nullable=False)  # rent, salary, utility, other
    amount = Column(Numeric(10,2), nullable=False)
    date = Column(DateTime, nullable=False)
    description = Column(String(255), nullable=True)