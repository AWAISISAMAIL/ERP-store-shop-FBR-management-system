from sqlalchemy import Column, Integer, String, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from models.base import Base, AuditMixin
import enum

class EmployeeStatus(str, enum.Enum):
    active = "active"
    suspended = "suspended"
    left = "left"

class Employee(Base, AuditMixin):
    __tablename__ = "employees"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    phone = Column(String(20), nullable=True)
    address = Column(String(255), nullable=True)
    status = Column(SQLEnum(EmployeeStatus), default=EmployeeStatus.active, nullable=False)

    user = relationship("User", backref="employee_profile")