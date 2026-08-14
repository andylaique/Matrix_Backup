from fastapi.security import OAuth2PasswordBearer
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from typing import Optional 

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="registration/login")


class RegistrationCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    password: str = Field(..., min_length=8, description="Must be at least 8 characters") 
    confirm_password: str
    location: str 
    role: Optional[str] = "user" 

    @field_validator('confirm_password')
    @classmethod
    def passwords_match(cls, v, info):
        if 'password' in info.data and v != info.data['password']:
            raise ValueError('Passwords do not match')
        return v

class RegistrationUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    location: Optional[str] = None
    role: Optional[str] = None

class RegistrationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: UUID    
    first_name: str
    last_name: str
    email: Optional[EmailStr] = None
    location: str
    role: str  
    created_at: datetime

class PasswordChangeRequest(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=8)
    confirm_new_password: str

    @field_validator('confirm_new_password')
    @classmethod
    def passwords_match(cls, v, values):
        if 'new_password' in values.data and v != values.data['new_password']:
            raise ValueError('Passwords do not match')
        return v

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    reset_token: str
    new_password: str = Field(..., min_length=8)
    confirm_new_password: str

    @field_validator('confirm_new_password')
    @classmethod
    def passwords_match(cls, v, values):
        if 'new_password' in values.data and v != values.data['new_password']:
            raise ValueError('Passwords do not match')
        return v