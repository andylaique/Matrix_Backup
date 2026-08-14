import uuid
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from database import Base
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey  
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship  

class PendingAdmin(Base):
    __tablename__ = "pending_admins"

    pending_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, nullable=False, unique=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    location = Column(String, nullable=False)
    
    requested_by = Column(UUID(as_uuid=True), ForeignKey("registration.user_id"), nullable=False) 
    
    approval_count = Column(Integer, default=0, nullable=False)
    approved_by_ids = Column(ARRAY(UUID(as_uuid=True)), default=[], nullable=False)

    requested_at = Column(DateTime, nullable=False, default=func.now())
    
    requester = relationship("Registration", foreign_keys=[requested_by], overlaps="pending_requests")