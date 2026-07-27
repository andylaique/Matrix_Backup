from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr
from typing import Optional 

class RegistrationCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    location: str 

class RegistrationUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    location: Optional[str] = None

class RegistrationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int    
    username: str
    email: EmailStr
    location: str
    created_at: datetime
