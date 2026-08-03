import os
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from typing import Optional
import bcrypt
import jwt 
from config import settings
from Matrix.repositories.registration import registration
from Matrix.schemas.registration import RegistrationUpdate, RegistrationCreate
from Matrix.services.crypto import encrypt_email, decrypt_email, hash_email 

def get_user(db: Session, user_id: UUID):
    user = registration.get(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return user

def get_user_by_name_string(db: Session, full_name_string: str):
    parts = full_name_string.strip().split(maxsplit=1)
    
    first_name = parts[0] if len(parts) > 0 else ""
    last_name = parts[1] if len(parts) > 1 else ""
    
    user = registration.get_by_first_name(db, first_name, last_name)
    return user

def get_user_by_first_name(db: Session, first_name: str, last_name: str):
    user = registration.get_by_first_name(db, first_name, last_name)
    return user

def list_users(db: Session):
    return registration.list_users(db)

def create_user(db: Session, data: RegistrationCreate):
    existing_first_name = get_user_by_first_name(db, data.first_name, data.last_name)
    if existing_first_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="User with this name already exists"
        )
        
    target_hash = hash_email(data.email)
    existing_email = db.query(registration.model).filter(
        registration.model.email_hash == target_hash
    ).first()
    
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered"
        )

    user_data = data.model_dump()
    plain_password = user_data.pop("password")

    salt = bcrypt.gensalt()
    hashed_bytes = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    user_data["password"] = hashed_bytes.decode("utf-8")
    
    user_data["email"] = encrypt_email(data.email)
    user_data["email_hash"] = target_hash 
    
    user_data["is_verified"] = False 
    
    user = registration.create(db, user_data)
    return user

def update_user(db: Session, user_id: UUID, data: RegistrationUpdate):
    user = get_user(db, user_id)
    update_data = data.model_dump(exclude_unset=True)
    
    if "password" in update_data:
        plain_password = update_data.pop("password")
        salt = bcrypt.gensalt()
        hashed_bytes = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
        update_data["password"] = hashed_bytes.decode("utf-8")
        
    return registration.update(db, user, update_data)

def delete_user(db: Session, user_id: UUID):
    user = get_user(db, user_id)
    registration.delete(db, user)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    plain_bytes = plain_password.encode("utf-8")
    hashed_bytes = hashed_password.encode("utf-8")
    return bcrypt.checkpw(plain_bytes, hashed_bytes)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.ALGORITHM)
