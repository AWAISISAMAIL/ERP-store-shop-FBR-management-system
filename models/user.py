from sqlalchemy import Column, Integer, String, Enum as SQLEnum, Boolean
from models.base import Base, AuditMixin, SoftDeleteMixin
import enum

class UserRole(str, enum.Enum):
    owner = "owner"
    employee = "employee"

class User(Base, AuditMixin, SoftDeleteMixin):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.employee, nullable=False)
    is_active = Column(Boolean, default=True)