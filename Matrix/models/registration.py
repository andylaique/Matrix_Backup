from database import Base
from sqlalchemy import (
    Column,
    Integer,
    DateTime,
    String
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from database import Base

class Registration(Base):
    __tablename__ = "registration"

    user_id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    location = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now())

    metrics = relationship("Metrics", back_populates="user")
