from fastapi.security import OAuth2PasswordBearer
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr
from typing import Optional 

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="registration/login")


class RegistrationCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    password: str
    location: str 
    role: Optional[str] = "user" 

class RegistrationUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    location: Optional[str] = None
    role: Optional[str] = None

class RegistrationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: UUID    
    first_name: str
    last_name: str
    email: EmailStr
    location: str
    role: str  
    created_at: datetime