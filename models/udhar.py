from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base, AuditMixin
import enum

class UdharStatus(str, enum.Enum):
    pending = "pending"
    paid = "paid"

class Udhar(Base, AuditMixin):
    __tablename__ = "udhar"
    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String(100), nullable=False)
    amount = Column(Float, nullable=False)                     # original amount
    remaining_amount = Column(Float, nullable=False)           # how much still to pay
    date = Column(DateTime, nullable=False)
    status = Column(SQLEnum(UdharStatus), default=UdharStatus.pending)
    paid_date = Column(DateTime, nullable=True)                # when fully paid
    notes = Column(String(255), nullable=True)
    sale_id = Column(Integer, ForeignKey("sales.id"), nullable=True)

    payments = relationship("UdharPayment", back_populates="udhar")

class UdharPayment(Base, AuditMixin):
    __tablename__ = "udhar_payments"
    id = Column(Integer, primary_key=True, index=True)
    udhar_id = Column(Integer, ForeignKey("udhar.id"), nullable=False)
    amount = Column(Float, nullable=False)                     # amount paid in this installment
    payment_date = Column(DateTime, nullable=False)
    notes = Column(String(255), nullable=True)

    udhar = relationship("Udhar", back_populates="payments")