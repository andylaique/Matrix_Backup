import os
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from typing import Optional
import bcrypt
from jose import jwt 
from config import settings
from secure_reader.repositories.registration import registration
from secure_reader.models.registration import Registration
from secure_reader.schemas.registration import RegistrationUpdate, RegistrationCreate
from secure_reader.services.crypto import encrypt_email, decrypt_email, hash_email 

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
    target_hash = hash_email(data.email)
    existing_email = db.query(registration.model).filter(
        registration.model.email_hash == target_hash
    ).first()
    
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="User with this Email already registered"
        )

    user_data = data.model_dump()
    user_data.pop("confirm_password", None)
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
    if isinstance(data, dict):
        update_data = data
    else:
        update_data = data.model_dump(exclude_unset=True)
    
    if "email" in update_data:
        new_email = update_data["email"]
        target_hash = hash_email(new_email)
        
        existing_email = db.query(registration.model).filter(
            registration.model.email_hash == target_hash,
            registration.model.user_id != user_id  
        ).first()
        
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="This email is already taken by another user."
            )
            
        update_data["email_hash"] = target_hash
        update_data["email"] = encrypt_email(new_email)
    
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


def get_monthly_registration_stats(db: Session):
    from sqlalchemy import func, extract
    
    monthly_stats = (
        db.query(
            extract('month', Registration.created_at).label('month_num'),
            func.count(Registration.user_id).label('count')
        )
        .group_by('month_num')
        .all()
    )
    
    month_map = {
        1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
        7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"
    }
    
    result = []
    for stat in monthly_stats:
        month_name = month_map.get(int(stat.month_num), "Unknown")
        result.append({"month": month_name, "users": stat.count})
        
    return result


def get_regional_registration_stats(db: Session):
    from sqlalchemy import func
    
    regional_stats = (
        db.query(
            Registration.location,
            func.count(Registration.user_id).label('count')
        )
        .group_by(Registration.location)
        .all()
    )
    
    result = []
    for stat in regional_stats:
        result.append({"region": stat.location, "usage": stat.count})
        
    return result

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.PRIVATE_KEY, algorithm="RS256")
