import uuid
from sqlalchemy.dialects.postgresql import ENUM as PostgresEnum, UUID

from database import Base
from sqlalchemy import (
    Column,
    Boolean,
    DateTime,
    String
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum as PyEnum


class Registration(Base):
    __tablename__ = "registration"
    user_id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    email_hash = Column(String, unique=True, index=True, nullable=False)   
    password = Column(String, nullable=False)
    location = Column(String, nullable=False)
    role = Column(String, default="user", nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now())
    is_verified = Column(Boolean, nullable=False, default=False)

    metrics = relationship("Metrics", back_populates="user")

class UserRole(str, PyEnum):
    USER = "user"
    ADMIN = "admin"

user_role_db_enum = PostgresEnum(UserRole, name="user_roles", create_type=True)