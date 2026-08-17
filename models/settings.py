from sqlalchemy import Column, Integer, String
from models.base import Base, TimestampMixin

class Setting(Base, TimestampMixin):
    __tablename__ = "settings"
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(String(255), nullable=False)
    group = Column(String(50), nullable=True)  # general, inventory, contact, etc.