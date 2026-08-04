from database import Base
from sqlalchemy import (
    Column,
    ForeignKey,
    Integer,
    DateTime
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID

class Metrics(Base):
    __tablename__ = "metrics"

    met_id = Column(Integer, primary_key=True, index=True)
    comments_purified = Column(Integer, nullable=False)
    images_described = Column(Integer, nullable=False)
    datetimestamp = Column(DateTime, nullable=False, default=func.now())
    user_id = Column(UUID(as_uuid=True), ForeignKey("registration.user_id"), nullable=False)
    

    user = relationship("Registration", back_populates="metrics")