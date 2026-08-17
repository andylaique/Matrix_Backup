from pydantic import BaseModel, EmailStr
from uuid import UUID
from datetime import datetime

class PendingAdminCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr

class PendingAdminRead(BaseModel):
    model_config = {"from_attributes": True}


    pending_id: UUID
    email: str
    first_name: str
    last_name: str
    location: str = "Not Specified"
    requested_by: UUID
    approval_count: int
    requested_at: datetime