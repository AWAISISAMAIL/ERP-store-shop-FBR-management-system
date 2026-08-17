from sqlalchemy import Column, Integer, String, Boolean, DateTime
from models.base import Base
from datetime import datetime

class LoginAttempt(Base):
    __tablename__ = "login_attempts"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), nullable=False, index=True)
    attempt_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    success = Column(Boolean, default=False, nullable=False)
    ip_address = Column(String(50), nullable=True)